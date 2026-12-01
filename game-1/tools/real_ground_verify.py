#!/usr/bin/env python3
"""Verify every link of the position -> lat/lon -> mosaic-UV chain.

1. glTF x = east:  BUILDINGS meshes must span x in [-6195, -885] m
   (the OSM extraction bbox 126.67-126.73 E around lon0=126.74).
2. Full chain via roads: OSM highway coords (local metres) -> lon/lat ->
   mosaic u/v (v measured from the top = north) must correlate best with the
   satellite's thin-feature response in the IDENTITY orientation. Any flip
   (mirrored u, mirrored v, both) winning instead means the mapping is wrong.
3. Elevation sanity: terrain vertex y vs DEM sampled at the vertex's
   (lon, lat) must correlate ~1.
4. Material/accessor details needed for the surgical edit, printed.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from glb_io import accessor_array, read_glb

GAME1 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # tools/ -> game-1/
GLB = f"{GAME1}/assets/models/oido_final_map.glb"
MOSAIC = f"{GAME1}/assets/textures/oido_satellite_z16.jpg"
META = os.path.join(GAME1, "assets/textures/oido_satellite_z16.json")
LAYERS = f"{GAME1}/data/osm/oido_all_layers.json"
DEM = f"{GAME1}/data/osm/oido_dem.json"

DS = 7      # mosaic downsample factor for correlation
CELL = 4    # box-sum radius (downsampled px)

LON0, LAT0 = 126.74, 37.345
MPLON, MPLAT = 88499.09869941925, 110540.0


def box_sum(a, r):
    from numpy.lib.stride_tricks import sliding_window_view
    a = np.pad(a, r, mode="edge")
    w = sliding_window_view(a, (2 * r + 1, 2 * r + 1))
    return w.sum(axis=(2, 3))


def corr(a, b):
    a = a.ravel() - a.mean()
    b = b.ravel() - b.mean()
    return float((a * b).sum() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))


def main():
    js, bin_data = read_glb(GLB)
    meta = json.load(open(META))
    layers = json.load(open(LAYERS))

    # node name -> (mesh idx, primitive POSITION accessor)
    pos_acc = {}
    for n in js["nodes"]:
        nm = n.get("name", "?")
        m = js["meshes"][n["mesh"]]
        pos_acc[nm] = m["primitives"][0]["attributes"]["POSITION"]

    def verts(name):
        return accessor_array(js, bin_data, pos_acc[name])

    # ---- 1. x = east check on buildings -------------------------------
    allb = np.concatenate([verts(n) for n in pos_acc if n.startswith("BUILDINGS")])
    print(f"buildings x range: {allb[:,0].min():.0f}..{allb[:,0].max():.0f} m "
          f"(expect ~ -6195..-885 if x=east)")
    print(f"buildings z range: {allb[:,2].min():.0f}..{allb[:,2].max():.0f} m")
    x_ok = allb[:, 0].min() < -2000 and allb[:, 0].max() < -500
    print("X=EAST CHECK:", "PASS" if x_ok else "FAIL")

    sea = verts("SEA_SURFACE")
    print(f"sea surface x range: {sea[:,0].min():.0f}..{sea[:,0].max():.0f} "
          f"(west/negative if x=east)")
    x_ok2 = sea[:, 0].min() < allb[:, 0].min()
    print("SEA-WEST CHECK:", "PASS" if x_ok2 else "FAIL")

    # ---- 2. road <-> satellite orientation -----------------------------
    W, H = meta["width"], meta["height"]
    w, h = W // DS, H // DS

    def uv(lon, lat):
        u = (lon - meta["lon_min"]) / (meta["lon_max"] - meta["lon_min"])
        v = (meta["lat_max"] - lat) / (meta["lat_max"] - meta["lat_min"])
        return u * w, v * h

    img = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(img)
    n_seg = 0
    for hw in layers["categories"]["highway"]:
        pts = [(LON0 + x / MPLON, LAT0 + y / MPLAT) for x, y in hw["coords"]]
        px = [uv(lo, la) for lo, la in pts]
        for p, q in zip(px, px[1:]):
            dr.line([p, q], fill=255, width=2)
            n_seg += 1
    road = np.asarray(img, np.float32) / 255.0
    print(f"road raster: {n_seg} segments drawn")

    road_dens = box_sum(road, CELL)

    im = np.asarray(Image.open(MOSAIC).convert("L").resize((w, h)), np.float32)
    gy, gx = np.gradient(im)
    resp = box_sum(np.hypot(gx, gy), CELL)

    tests = {
        "identity (mapping as intended)": resp,
        "flip u (mirrored east-west)":    resp[:, ::-1],
        "flip v (mirrored north-south)":  resp[::-1, :],
        "flip both (180 deg)":            resp[::-1, ::-1],
    }
    print("\nroad-density vs satellite-response correlation:")
    best, best_c = None, -2
    for name, r in tests.items():
        c = corr(road_dens, r)
        if c > best_c:
            best, best_c = name, c
        print(f"  {name:34s} r = {c:+.4f}")
    orient_ok = best.startswith("identity") and best_c > 0.1
    print("ROAD-ORIENTATION CHECK:", "PASS" if orient_ok else f"FAIL (winner: {best})")

    # ---- 3. terrain elevation vs DEM ----------------------------------
    dem = json.load(open(DEM))
    elev = np.asarray(dem["elev"], np.float32)  # rows: lat axis, cols: lon axis
    ny, nx = dem["ny"], dem["nx"]
    if elev.shape != (ny, nx):
        elev = elev.reshape(ny, nx)
    t = verts("TERRAIN_SRTM")
    lon = LON0 + t[:, 0] / MPLON
    lat = LAT0 - t[:, 2] / MPLAT     # glTF z = -north (Blender -> glTF)
    fx = np.clip((lon - dem["lon_min"]) / (dem["lon_max"] - dem["lon_min"])
                 * (nx - 1), 0, nx - 1)
    fy = np.clip((dem["lat_max"] - lat) / (dem["lat_max"] - dem["lat_min"])
                 * (ny - 1), 0, ny - 1)
    x0i, y0i = fx.astype(int), fy.astype(int)
    x1i, y1i = np.clip(x0i + 1, 0, nx - 1), np.clip(y0i + 1, 0, ny - 1)
    tx, ty = fx - x0i, fy - y0i
    # DEM row order discovered: try rows = north->south (y index from lat_max)
    d = (elev[y0i, x0i] * (1 - tx) * (1 - ty) + elev[y0i, x1i] * tx * (1 - ty)
         + elev[y1i, x0i] * (1 - tx) * ty + elev[y1i, x1i] * tx * ty)
    c_ns = np.corrcoef(d, t[:, 1])[0, 1]
    d2 = (elev[::-1][y0i, x0i] * (1 - tx) * (1 - ty) + elev[::-1][y0i, x1i] * tx * (1 - ty)
          + elev[::-1][y1i, x0i] * (1 - tx) * ty + elev[::-1][y1i, x1i] * tx * ty)
    c_sn = np.corrcoef(d2, t[:, 1])[0, 1]
    print(f"\nterrain-y vs DEM elevation: rows N->S r={c_ns:+.4f}, rows S->N r={c_sn:+.4f}")
    print("ELEVATION CHECK:", "PASS" if max(c_ns, c_sn) > 0.98 else "FAIL")

    # ---- 4. facts for the edit ----------------------------------------
    print("\n--- edit facts ---")
    terr = js["meshes"][13]["primitives"][0]
    print("terrain prim attrs:", terr["attributes"], "material:", terr["material"])
    for i in (11, 12):
        print(f"material {i}:", json.dumps(js["materials"][i])[:220])
    print("landuse nodes:", [i for i, n in enumerate(js["nodes"])
                             if n.get("name", "").startswith("LANDUSE")])
    print("n bufferViews:", len(js["bufferViews"]),
          "buffer byteLength:", js["buffers"][0]["byteLength"])

    ok = x_ok and x_ok2 and orient_ok and max(c_ns, c_sn) > 0.98
    print("\nALL CHECKS:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
