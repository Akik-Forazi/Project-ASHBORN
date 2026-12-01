#!/usr/bin/env python3
"""Stage 6 — real ground: download Esri World Imagery tiles for the Oido bbox
(z=16) and mosaic them into one JPEG covering the terrain extent.

Geographic frame (from game-1/data/osm/oido_all_layers.json projection):
  lon0=126.74, lat0=37.345, m_per_lon=88499.0987, m_per_lat=110540.0
  local east = (lon-lon0)*m_per_lon, north = (lat-lat0)*m_per_lat
Terrain mesh (oido_final_map.glb, glTF space) spans the DEM bbox
  126.63-126.77 E, 37.30-37.39 N  ->  x in [-9734.9, 2655.0], z in [-4974.3, 4974.3]
with glTF z = -north.

Output:
  tiles  -> /tmp/oido_tiles/          (cache, untrusted downloaded data)
  mosaic -> game-1/assets/textures/oido_satellite_z16.jpg
  meta   -> assets/textures/oido_satellite_z16.json  (exact mosaic geo bounds)
"""
import json
import math
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

GAME1 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # tools/ -> game-1/
TILE_DIR = "/tmp/oido_tiles"
META_OUT = os.path.join(GAME1, "assets/textures/oido_satellite_z16.json")
MOSAIC_OUT = os.path.join(GAME1, "assets/textures/oido_satellite_z16.jpg")

Z = 16
# Cover the DEM bbox plus a small margin so the terrain never samples outside.
LON_MIN, LON_MAX = 126.625, 126.775
LAT_MIN, LAT_MAX = 37.295, 37.395

URL = ("https://server.arcgisonline.com/ArcGIS/rest/services/"
       "World_Imagery/MapServer/tile/{z}/{y}/{x}")


def deg2tile(lon, lat, z):
    n = 2 ** z
    xt = (lon + 180.0) / 360.0 * n
    yh = math.asinh(math.tan(math.radians(lat)))
    yt = (1.0 - yh / math.pi) / 2.0 * n
    return xt, yt


def tile2deg(xt, yt, z):
    n = 2 ** z
    lon = xt / n * 360.0 - 180.0
    lat = math.degrees(math.atan(math.sinh(math.pi * (1.0 - 2.0 * yt / n))))
    return lon, lat


def fetch(tile):
    x, y = tile
    dest = os.path.join(TILE_DIR, f"{Z}_{y}_{x}.jpg")
    if os.path.exists(dest) and os.path.getsize(dest) > 500:
        return dest, True
    url = URL.format(z=Z, x=x, y=y)
    last_err = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r, open(dest, "wb") as f:
                f.write(r.read())
            if os.path.getsize(dest) > 500:
                return dest, True
        except Exception as e:  # noqa: BLE001
            last_err = e
    print(f"  FAIL tile {x},{y}: {last_err}", file=sys.stderr)
    return dest, False


def main():
    os.makedirs(TILE_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(MOSAIC_OUT), exist_ok=True)

    xne, yne = deg2tile(LON_MAX, LAT_MAX, Z)   # north-east -> largest x, smallest y
    xsw, ysw = deg2tile(LON_MIN, LAT_MIN, Z)   # south-west -> smallest x, largest y
    x0, y0 = math.floor(xsw), math.floor(yne)
    x1, y1 = math.floor(xne), math.floor(ysw)
    cols, rows = x1 - x0 + 1, y1 - y0 + 1
    print(f"tiles: x {x0}..{x1} ({cols}), y {y0}..{y1} ({rows}) -> {cols*rows} tiles")

    tiles = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    ok = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        for dest, good in ex.map(fetch, tiles):
            ok += 1 if good else 0
    print(f"downloaded ok: {ok}/{len(tiles)}")
    if ok < len(tiles):
        sys.exit("missing tiles — retry the script (cache keeps good tiles)")

    from PIL import Image
    W, H = cols * 256, rows * 256
    mosaic = Image.new("RGB", (W, H))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            im = Image.open(os.path.join(TILE_DIR, f"{Z}_{y}_{x}.jpg")).convert("RGB")
            mosaic.paste(im, ((x - x0) * 256, (y - y0) * 256))
    print("mosaic", mosaic.size)

    # exact geographic bounds of the mosaic frame (edges of outer tiles)
    lon_w, lat_n = tile2deg(x0, y0, Z)
    lon_e, lat_s = tile2deg(x1 + 1, y1 + 1, Z)
    meta = {
        "zoom": Z, "width": W, "height": H,
        "lon_min": lon_w, "lon_max": lon_e,
        "lat_min": lat_s, "lat_max": lat_n,
        "source": "Esri World Imagery (attribution: Esri, Maxar, Earthstar Geographics)",
    }
    print("bounds", lon_w, lon_e, lat_s, lat_n)

    mosaic.save(MOSAIC_OUT, "JPEG", quality=88)
    with open(META_OUT, "w") as f:
        json.dump(meta, f, indent=2)
    print("saved", MOSAIC_OUT, os.path.getsize(MOSAIC_OUT), "bytes")
    print("saved", META_OUT)


if __name__ == "__main__":
    main()
