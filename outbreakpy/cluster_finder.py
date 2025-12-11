"""
cluster_finder.py
===============================

This is the core module of OutbreakPy. It gets events from a specified file,
chunks them for efficiency, and generates a list of spatiotemporal event clusters.
"""

import csv
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

def get_events(file, crs, start_time, end_time):
    """
    This function loads Storm Prediction Center initpoint files into a GeoDataFrame
    and subsets events according to a given start and end time.
    
    Parameters
    ----------
    file : str
        Path to the input file containing event data.
    crs : int, str, or pyproj.CRS
        Target coordinate reference system to which the events will be
        reprojected. Can be an EPSG code (e.g., 5070), a string, or a
        `pyproj.CRS` object.
    start_time : str or pandas.Timestamp
        Start of the time range for filtering events. Must be compatible
        with pandas datetime indexing.
    end_time : str or pandas.Timestamp
        End of the time range for filtering events. Must be compatible
        with pandas datetime indexing.

    Returns
    -------
    geopandas.GeoDataFrame
        A subset of the input events filtered by the specified time range
        and reprojected to the given CRS. The GeoDataFrame is indexed by
        datetime.

    Raises
    ------
    FileNotFoundError
        If the input file cannot be found.
    ValueError
        If the date/time columns cannot be parsed into valid datetimes.
    KeyError
        If required columns ('date', 'time') are missing from the file.
    """
    events = gpd.read_file(file)
    events['datetime'] = pd.to_datetime(events['date'] + ' ' + events['time'])
    events_subset = events.set_index('datetime').sort_index().loc[start_time:end_time].to_crs(crs)
    return events_subset

def get_events_from_csv(file, crs, start_time, end_time,
                        lat_col='lat', lon_col='lon',
                        date_col='date', time_col='time',
                        group_col=None):
    """
    Read events from a CSV file and return a list of GeoDataFrames
    filtered by datetime range. This function is still under construction.

    Parameters
    ----------
    file : str
        Path to CSV file.
    crs : str or dict
        Coordinate reference system (e.g., 'EPSG:4326').
    start_time : str or pd.Timestamp
        Start of datetime range.
    end_time : str or pd.Timestamp
        End of datetime range.
    lat_col : str
        Column name for latitude.
    lon_col : str
        Column name for longitude.
    date_col : str
        Column name for date.
    time_col : str
        Column name for time.
    group_col : str, optional
        Column name to group events into separate GeoDataFrames.

    Returns
    -------
    list of GeoDataFrames
    """

    df = pd.read_csv(file)
    df['datetime'] = pd.to_datetime(df[date_col] + ' ' + df[time_col])
    df = df.set_index('datetime').sort_index().loc[start_time:end_time]
    geometry = gpd.points_from_xy(df[lon_col], df[lat_col])
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs=crs)
    if group_col:
        gdfs = [group.to_crs(crs) for _, group in gdf.groupby(group_col)]
    else:
        gdfs = [gdf.to_crs(crs)]
    return gdfs

def get_event_chunks(events_subset, tdelta, minsize):
    """
    This function separates events_subset into temporal chunks according to
    time gaps between consecutive events, saving only those big enough to
    contain at least one cluster, in order to make get_clusters() run faster.

    Parameters
    ----------
    events_subset : geopandas.GeoDataFrame
        A GeoDataFrame of events indexed by datetime
    tdelta : pandas.Timedelta or str
        The threshold time gap
    minsize : int
        Minimum number of events required for a chunk to be included in the output.

    Returns
    -------
    list of geopandas.GeoDataFrame
        A list of GeoDataFrames, each containing a "chunk" of events.
    """
    events_subset = events_subset.sort_index()
    diffs = events_subset.index.to_series().diff()
    new_chunk = (diffs > tdelta).cumsum()
    chunk_list = [
        gpd.GeoDataFrame(group, crs=events_subset.crs)
        for _, group in events_subset.groupby(new_chunk)
        if len(group) >= minsize
    ]
    return chunk_list

class UnionFind:
    def __init__(self, elements):
        """
        Initialize the Union-Find structure.

        Parameters
        ----------
        elements : iterable
            Collection of elements to initialize as separate sets.
        """
        self.parent = {e: e for e in elements}
        self.rank = {e: 0 for e in elements}

    def find(self, x):
        """
        Find the representative (root) of the set containing `x`.

        Uses path compression to flatten the structure for efficiency.

        Parameters
        ----------
        x : hashable
            Element to locate.

        Returns
        -------
        hashable
            The representative element of the set containing `x`.
        """
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])  # path compression
        return self.parent[x]

    def union(self, x, y):
        """
        Merge the sets containing `x` and `y`.

        Uses union by rank to keep the tree shallow.

        Parameters
        ----------
        x, y : hashable
            Elements whose sets should be merged.

        Returns
        -------
        None
        """
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return
        if self.rank[rx] < self.rank[ry]:
            self.parent[rx] = ry
        elif self.rank[rx] > self.rank[ry]:
            self.parent[ry] = rx
        else:
            self.parent[ry] = rx
            self.rank[rx] += 1

def get_clusters(chunk_list, radius_m, tdelta, minsize):
    """
    Identify spatialtemporal clusters of events from a list of chunks
    generated by get_event_chunks(). Each chunk is spatially buffered
    by `radius_m` and grouped into candidate clusters. The unions of
    these candidate sets are determined and comitted to a list of clusters
    if they meet the minimum size requirement.

    Parameters
    ----------
    chunk_list : list of geopandas.GeoDataFrame
        List of event chunks, each indexed by datetime and containing
        geometries and an 'om' identifier column.
    radius_m : float
        Buffer radius in meters used to determine spatial proximity.
    tdelta : pandas.Timedelta or str
        Time gap threshold used to assess simultaneously with the spatial criterion.
    minsize : int
        Minimum number of events required for a cluster to be returned.
    Returns
    -------
    list of geopandas.GeoDataFrame
        A list of clusters, each represented as a GeoDataFrame.
    """
    clusters = []
    for i, chunk in enumerate(chunk_list):
        buffers = chunk.copy()
        buffers['geometry'] = buffers.geometry.buffer(radius_m)
        joined = gpd.sjoin(chunk, buffers, predicate="within")
        valid_pairs = joined[['om_left', 'om_right']].to_numpy()
        uf = UnionFind(chunk.om.values)
        for src, dst in valid_pairs:
            uf.union(src, dst)
        roots = [uf.find(om) for om in chunk.om.values]
        chunk = chunk.assign(root=roots)
        for _, group in chunk.groupby("root"):
            cluster = group.set_index("om").sort_index()
            if cluster.crs is None:
                cluster = cluster.set_crs(chunk.crs)
            if len(cluster) >= minsize:
                clusters.append(cluster)
    return clusters



