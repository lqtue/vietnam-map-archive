#!/usr/bin/env python3
"""Deflection of the vertical at the Mirador of Hanoi from EGM2008 (post hoc estimate, 10 Dec 2026).
Needs PROJ network access (reads a few tiles of us_nga_egm08_25.tif from cdn.proj.org).
    PROJ_NETWORK=ON python3 deflection_mirador.py"""
import numpy as np, pyproj
from pyproj import Transformer
pyproj.network.set_network_enabled(True)
tr = Transformer.from_crs("EPSG:4979", "EPSG:9518", always_xy=True)      # WGS 84 3D -> WGS 84 + EGM2008 height
LAT0, LON0, R, RHO = 21.0325, 105.8397, 6371000.0, 206264.8
N = lambda lat, lon: -tr.transform(lon, lat, 0.0)[2]                     # geoid undulation
for d in (0.02, 0.05, 0.1):
    dlat = (N(LAT0 + d, LON0) - N(LAT0 - d, LON0)) / (2 * d); dlon = (N(LAT0, LON0 + d) - N(LAT0, LON0 - d)) / (2 * d)
    xi = -dlat / (R * np.pi / 180) * RHO
    eta = -dlon / (R * np.cos(np.radians(LAT0)) * np.pi / 180) * RHO
    print(f"step {d} deg: N {N(LAT0, LON0):.2f} m, xi {xi:+.2f}\", eta {eta:+.2f}\", astro minus geodetic longitude {eta / np.cos(np.radians(LAT0)):+.2f}\"")
