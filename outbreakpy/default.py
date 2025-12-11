"""
default.py
===============================

This file contains the default file paths for frequently used datasets, along with default color value settings.
"""

import cartopy.crs as ccrs

def tornado_touchdowns():
    """
    Returns default relative file path and color scheme for tornado touchdown shapefile as tuple.
    
    Returns
    -------
    tuple of (string, string)
        A tuple containing:
        - The relative file path
        - The default color
    """
    fpath = r"outbreakpy/eventdata/1950-2024-torn-initpoint/"
    fname = r"1950-2024-torn-initpoint.shp"
    colorscheme = "red"
    file = fpath+fname
    return file, colorscheme
    
def wind_reports():
    """
    Returns default relative file path and color scheme for wind damage report shapefile as tuple
    
    Returns
    -------
    tuple of (string, string)
        A tuple containing:
        - The relative file path
        - The default color
    """
    fpath = r"outbreakpy/eventdata/1955-2024-wind-initpoint/"
    fname = r"1955-2024-wind-initpoint.shp"
    colorscheme = "blue"
    file = fpath+fname
    return file, colorscheme

def hail_reports():
    """
    Returns default relative file path and color scheme for hail damage report shapefile as tuple
    
    Returns
    -------
    tuple of (string, string)
        A tuple containing:
        - The relative file path
        - The default color
    """
    fpath = r"outbreakpy/eventdata/1955-2024-hail-initpoint/"
    fname = "1955-2024-hail-initpoint.shp"
    colorscheme = "green"
    file = fpath+fname
    return file, colorscheme

def crs_and_proj():
    """
    Return the default coordinate reference system (CRS) and projection.

    Returns
    -------
    tuple of (int, cartopy.crs.Projection)
        A tuple containing:
        - int : The EPSG code for the default CRS (5070, NAD83 / Conus Albers)
        - cartopy.crs.AlbersEqualArea : Cartopy projection object with central
          longitude -96, central latitude 23, and standard parallels (29.5, 45.5).
    """
    crs = 5070
    proj = ccrs.AlbersEqualArea(central_longitude=-96, central_latitude=23, standard_parallels=(29.5, 45.5))
    return crs, proj