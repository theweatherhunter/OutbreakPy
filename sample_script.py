"""
sample_script.py
"""
import pandas as pd
from outbreakpy import *

# Select the default coordinate reference system. This is not recommended to be changed.
crs, proj = default.crs_and_proj()

# Select the event type. Default options are default.tornado_touchdowns(), default.wind_reports(), and default.hail_reports().
event_type, plot_color = default.tornado_touchdowns()

# Select spatiotemporal clustering criteria
tdelta = pd.Timedelta(hours=3)
radius_m = 50000 #meters
minsize = 50

# Select temporal search bounds. If choosing time intervals greater than a year, it is recommended to set a minsize of 10 or higher to prevent long runtimes.
start_time = pd.to_datetime("2011-04-26 00:00:00")
end_time = pd.to_datetime("2011-04-29 00:00:00")

# Get a list of events of the specified type, subsetted according to the temporal search bounds defined above
event_list = cluster_finder.get_events(event_type, crs, start_time, end_time)

# Break event_list into candidate chunks for significantly faster processing time
event_chunks = cluster_finder.get_event_chunks(event_list, tdelta, minsize)

# Identify spatiotemporal clusters within each chunk and return a complete list of clusters
clusters = cluster_finder.get_clusters(event_chunks, radius_m, tdelta, minsize)

# Get a set of cluster bounds and export as a geojson
cluster_bounds = cluster_manager.get_cluster_bounds(clusters)
cluster_manager.export_cluster_bounds(cluster_bounds)