#!/usr/bin/env python3
"""Stage 6b — sharper ground: z=17 Esri World Imagery (0.95 m/px) as four
quadrant mosaics (each stays under the 8192px engine-safe texture cap).

Splits the DEM bbox (126.63-126.77 E, 37.30-37.39 N) at lon 126.70 / lat
37.345 into 4 quadrants ~6.2 x 5.0 km -> ~6.6k x 5.4k px each with a small
overlap margin so terrain quads straddling a split line sample valid texels.

Output:
  tiles      -> /tmp/oido_tiles17/   (cache)
  mosaics    -> game-1/assets/textures/oido_satellite_z17_q{0..3}.jpg
  meta       -> assets/textures/oido_satellite_z17_meta.json (post-crop geo bounds)
"""
import json
import math
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

GAME1 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # tools/ -> game-1/
TILE_DIR = "/tmp/oido_tiles17"
META_OUT = os.path.join(GAME1, "assets/textures/oido_satellite_z17_meta.json")

Z = 17
QUADS = {
    "q0": (126.63, 126.70, 37.345, 37.39),   # NW
    "q1": (126.70, 126.77, 37.345, 37.39),   # NE
    "q2": (126.63, 126.70, 37.30, 37.345),   # SW
    "q3": (126.70, 126.77, 37.30, 37.345),   # SE
}
MARGIN_DEG = 0.0008  # ~70-90 m overlap past each split line

URL = ("https://server.arcgisonline.com/ArcGIS/rest/services/"
       "World_Imagery/MapServer/tile/{z}/{y}/{x}")


def deg2tilef(lon, lat, z):
    n = 2 ** z
    xt = (lon + 180.0) / 360.0 * n
    yh = math.asinh(math.tan(math.radians(lat)))
    yt = (1.0 - yh / math.pi) / 2.0 * n
    return xt, yt


def tilef2deg(xt, yt, z):
    n = 2 ** z
    lon = xt / n * 360.0 - 180.0
    lat = math.degrees(math.atan(math.sinh(math.pi * (1.0 - 2.0 * yt / n))))
    return lon, lat


def fetch(tile):
    x, y = tile
    dest = os.path.join(TILE_DIR, f"{Z}_{y}_{x}.jpg")
    if os.path.exists(dest) and os.path.getsize(dest) > 500:
        return True
    url = URL.format(z=Z, x=x, y=y)
    for _ in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r, open(dest, "wb") as f:
                f.write(r.read())
            if os.path.getsize(dest) > 500:
                return True
        except Exception:
            continue
    print(f"  FAIL tile {x},{y}", file=sys.stderr)
    return False


def main():
    from PIL import Image
    os.makedirs(TILE_DIR, exist_ok=True)

    # tile ranges per quadrant (covering bounds + margin)
    ranges = {}
    all_tiles = set()
    for q, (lo0, lo1, la0, la1) in QUADS.items():
        x0f, y0f = deg2tilef(lo0 - MARGIN_DEG, la1 + MARGIN_DEG, Z)  # SW? no: left/top
        x1f, y1f = deg2tilef(lo1 + MARGIN_DEG, la0 - MARGIN_DEG, Z)
        x0, y0 = math.floor(x0f), math.floor(y0f)
        x1, y1 = math.floor(x1f), math.floor(y1f)
        ranges[q] = (x0, y0, x1, y1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                all_tiles.add((x, y))
    print(f"tiles to fetch: {len(all_tiles)}")

    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(fetch, sorted(all_tiles)))
    ok = sum(results)
    print(f"downloaded ok: {ok}/{len(all_tiles)}")
    if ok < len(all_tiles):
        sys.exit("missing tiles — rerun (cache keeps good tiles)")

    meta = {"zoom": Z, "quadrants": {}, "margin_deg": MARGIN_DEG,
            "source": "Esri World Imagery (Esri, Maxar, Earthstar Geographics)"}
    for q, (lo0, lo1, la0, la1) in QUADS.items():
        x0, y0, x1, y1 = ranges[q]
        W, H = (x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256
        mosaic = Image.new("RGB", (W, H))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                im = Image.open(os.path.join(TILE_DIR, f"{Z}_{y}_{x}.jpg")).convert("RGB")
                mosaic.paste(im, ((x - x0) * 256, (y - y0) * 256))

        # exact pixel positions of the geographic crop (with margin)
        cleft, _ = deg2tilef(lo0 - MARGIN_DEG, 0, Z)
        cright, _ = deg2tilef(lo1 + MARGIN_DEG, 0, Z)
        _, ctop = deg2tilef(0, la1 + MARGIN_DEG, Z)
        _, cbot = deg2tilef(0, la0 - MARGIN_DEG, Z)
        left = int(round((cleft - x0) * 256))
        right = int(round((cright - x0) * 256))
        upper = int(round((ctop - y0) * 256))
        lower = int(round((cbot - y0) * 256))
        mosaic = mosaic.crop((left, upper, right, lower))

        # post-crop ACTUAL geographic bounds (drives the UV math)
        lon_a, _ = tilef2deg(x0 + left / 256.0, 0, Z)
        lon_b, _ = tilef2deg(x0 + right / 256.0, 0, Z)
        _, lat_a = tilef2deg(0, y0 + upper / 256.0, Z)
        _, lat_b = tilef2deg(0, y0 + lower / 256.0, Z)
        out = f"{GAME1}/assets/textures/oido_satellite_z17_{q}.jpg"
        mosaic.save(out, "JPEG", quality=87)
        meta["quadrants"][q] = {
            "lon_min": lon_a, "lon_max": lon_b,
            "lat_min": lat_b, "lat_max": lat_a,
            "width": mosaic.size[0], "height": mosaic.size[1],
        }
        print(f"{q}: {mosaic.size[0]}x{mosaic.size[1]} "
              f"lon {lon_a:.5f}..{lon_b:.5f} lat {lat_b:.5f}..{lat_a:.5f} "
              f"-> {os.path.getsize(out) // 1024} KB")

    with open(META_OUT, "w") as f:
        json.dump(meta, f, indent=2)
    print("saved", META_OUT)


if __name__ == "__main__":
    main()
