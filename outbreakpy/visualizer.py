"""
visualizer.py
===============================

This module is a thin wrapper around cartopy and matplotlib intended to aid in quick
visualization of cluster_finder results.
"""

import matplotlib.pyplot as plt
import cartopy.feature as cfeature

def plot_cluster(cluster, proj, title, counties=True, color="blue", edgecolor="black"):
    """
    Plot a geographic cluster on a map with a given projection.

    Parameters
    ----------
    cluster : geopandas.GeoDataFrame
        The cluster geometry to be plotted. 
    proj : cartopy.crs.Projection
        The cartopy projection to use for plotting (e.g., PlateCarree, LambertConformal).
    title : str
        Title of the plot.
    counties : bool, optional
        If True, include county boundaries in the plot. If False, only state boundaries
        are shown. Default is True.
    color : str, optional
        Face color for the cluster polygons. Default is "blue".
    edgecolor : str, optional
        Edge color for the cluster polygons. Default is "black".
    """
    fig = plt.figure()
    ax = plt.axes(projection=proj)
    if counties:
        print("Support for counties will be added soon!")
        ax.add_feature(cfeature.STATES, linewidth=0.5, edgecolor="gray")
    else:
        ax.add_feature(cfeature.STATES, linewidth=0.5, edgecolor="gray")
    cluster.plot(ax=ax, facecolor=color, edgecolor=edgecolor, transform=proj)
    plt.title(title)
    plt.show()

def clusterhist(clusters, bins=20, color="blue", edgecolor="black"):
    """
    Plot a histogram of cluster sizes.

    Parameters
    ----------
    clusters : list of array-like
        A list of clusters, where each cluster is an iterable of elements.
    bins : int, optional
        Number of bins to use in the histogram. Default is 20.
    color : str, optional
        Fill color for the histogram bars. Default is "blue".
    edgecolor : str, optional
        Edge color for the histogram bars. Default is "black".
    """
    cluster_sizes = [len(cluster) for cluster in clusters]
    plt.hist(cluster_sizes, bins=bins, color=color, edgecolor=edgecolor)
    plt.yscale("log")
    plt.xlabel("Cluster Size")
    plt.ylabel("Number of Clusters")
    plt.title("Cluster Size Histogram")
    plt.show()