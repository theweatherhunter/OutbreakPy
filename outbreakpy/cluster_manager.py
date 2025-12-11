"""
cluster_manager.py
===============================

This module handles convex hull calculations and the exporting of results.
"""

from shapely.geometry import MultiPoint
import geopandas as gpd
import pandas as pd

def export_cluster(cluster, name):
    """
    Export a single cluster to a GeoJSON file.

    Parameters
    ----------
    cluster : geopandas.GeoDataFrame
        The cluster to export.
    name : str
        Base filename (without extension) for the output file.
    """
    outfile = r'outbreakpy/output/' + name + ".geojson"
    cluster.to_file(outfile, driver='GeoJSON')

def export_clusters(clusters):
    """
    Export multiple clusters to individual GeoJSON files.
    Each cluster is saved with a sequential filename
    (e.g., cluster0.geojson, cluster1.geojson).

    Parameters
    ----------
    clusters : list of geopandas.GeoDataFrame
        List of clusters to export.
    """
    cluster_no = 0
    for cluster in clusters:
        outfile = r'outbreakpy/output/cluster' + str(cluster_no) + ".geojson"
        cluster.to_file(outfile, driver='GeoJSON')
        cluster_no += 1


def get_cluster_bounds(clusters):
    """
    Compute convex hulls for a list of clusters.

    Parameters
    ----------
    clusters : list of geopandas.GeoDataFrame
        Each cluster must contain point geometries.

    Returns
    -------
    geopandas.GeoDataFrame
        GeoDataFrame of convex hulls with a 'cluster_id' column
        and the CRS of the input clusters.
    """
    hulls = []
    for cluster in clusters:
        pts = list(cluster.geometry)
        mp = MultiPoint(pts)
        hull = mp.convex_hull
        hulls.append(hull)
    gdf_hulls = gpd.GeoDataFrame(
        {"cluster_id": range(len(hulls))},
        geometry=hulls,
        crs=clusters[0].crs
    )
    return gdf_hulls


def export_cluster_bounds(cluster_bounds):
    """
    Export convex hulls of clusters to a GeoJSON file.
    They are numbered in alignment with export_clusters() numbering.

    Parameters
    ----------
    cluster_bounds : geopandas.GeoDataFrame
        A single GeoDataFrame containing convex hull geometries.
    """
    outfile = r"outbreakpy/output/cluster_bounds.geojson"
    cluster_bounds.to_file(outfile, driver="GeoJSON")

