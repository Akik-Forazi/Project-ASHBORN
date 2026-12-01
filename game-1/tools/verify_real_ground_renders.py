#!/usr/bin/env python3
"""Statistical verification of the preview renders + a mosaic preview copy.

Because the renders cannot be eyeballed here, every claim is checked numerically:
  1. files exist, correct size, real pixel variance (not blank/sky-only)
  2. 01_top: within the projected map footprint, west strip (open sea) vs
     east strip (land) colour stats differ as expected
  3. 01_top vs the satellite mosaic through the exact camera geometry
     (inverse ray to ground plane): ground pixels must reproduce the mosaic
     (high Pearson r) — proves the UVs bind the real imagery in the map
  4. oblique/street: smooth blue sky at top, varied content at bottom
     (street v3: sky top, building variety mid-frame, asphalt band and
     zero sky at the bottom — camera above the draped road)
"""
import json
import os
import sys

import numpy as np
from PIL import Image

from render_real_ground_previews import Cam  # renamed from oido_render_previews

GAME1 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # tools/ -> game-1/
OUTDIR = f"{GAME1}/assets/previews/oido_realistic_map_views"
MOSAIC = f"{GAME1}/assets/textures/oido_satellite_z16.jpg"
META = os.path.join(GAME1, "assets/textures/oido_satellite_z16.json")

ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name} {detail}")


def corr(a, b):
    a = a.ravel() - a.mean()
    b = b.ravel() - b.mean()
    return float((a * b).sum() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))


def top_camera():
    # must match render_real_ground_previews.py's 01_top camera
    return Cam((-3540, 12400, 0), (-3540, 0, 0), 44.0, 1240, 998)


def main():
    meta = json.load(open(META))
    mosaic = np.asarray(Image.open(MOSAIC).convert("RGB"), np.float32)
    MH, MW = mosaic.shape[:2]

    # small mosaic preview for the user
    Image.open(MOSAIC).resize((1600, int(MH * 1600 / MW))).save(
        f"{OUTDIR}/00_satellite_mosaic.png")

    print("== file sanity ==")
    for f in ("00_satellite_mosaic.png", "01_top.png", "02_sea_oblique.png",
              "03_city_aerial.png", "04_street_level.png"):
        im = np.asarray(Image.open(f"{OUTDIR}/{f}").convert("RGB"), np.float32)
        check(f, im.std() > 8, f"size={im.shape[1]}x{im.shape[0]} std={im.std():.1f}")

    top = np.asarray(Image.open(f"{OUTDIR}/01_top.png").convert("RGB"), np.float32)
    H, W = top.shape[:2]
    cam = top_camera()

    # project DEM corners to find the map footprint on screen
    corners = np.array([[-9734.9, 0, -4974.3], [2655.0, 0, -4974.3],
                        [2655.0, 0, 4974.3], [-9734.9, 0, 4974.3]], np.float64)
    sx, sy, _ = cam.project(corners)
    x_lo, x_hi = int(np.floor(sx.min())), int(np.ceil(sx.max()))
    y_lo, y_hi = int(np.floor(sy.min())), int(np.ceil(sy.max()))
    check("map footprint covers most of the frame",
          (x_hi - x_lo) * (y_hi - y_lo) > 0.72 * W * H,
          f"footprint x {x_lo}..{x_hi} y {y_lo}..{y_hi} of {W}x{H}")

    print("== 01_top: west(sea) vs east(land) within the map ==")
    fw = (x_hi - x_lo) // 6
    west = top[y_lo:y_hi, x_lo:x_lo + fw].reshape(-1, 3).mean(0)
    east = top[y_lo:y_hi, x_hi - fw:x_hi].reshape(-1, 3).mean(0)
    print(f"   west mean RGB {west.round(1)}  east mean RGB {east.round(1)}")
    check("west and east are NOT the same image content",
          np.abs(west - east).max() > 3.0,
          f"max channel diff {np.abs(west - east).max():.1f}")

    print("== 01_top vs z17 quadrant textures (exact camera reprojection) ==")
    z17 = json.load(open(
        os.path.join(GAME1, "assets/textures/oido_satellite_z17_meta.json")))["quadrants"]
    qtex = {q: np.asarray(Image.open(
        f"{GAME1}/assets/textures/oido_satellite_z17_{q}.jpg").convert("RGB"),
        np.float32) for q in z17}
    py, px = np.mgrid[0:H, 0:W].astype(np.float64)
    # inverse ray through each pixel to the y=0 ground plane
    d = (cam.fwd[None, None, :]
         + ((px - W / 2) / cam.f)[..., None] * cam.right[None, None, :]
         + ((H / 2 - py) / cam.f)[..., None] * cam.up[None, None, :])
    t = -cam.eye[1] / d[..., 1]
    world = cam.eye[None, None, :] + t[..., None] * d
    lon = 126.74 + world[..., 0] / 88499.09869941925
    lat = 37.345 - world[..., 2] / 110540.0
    valid = np.zeros((H, W), bool)
    mregion = np.zeros((H, W, 3), np.float32)
    for q, qm in z17.items():
        m = ((lon >= qm["lon_min"]) & (lon < qm["lon_max"])
             & (lat >= qm["lat_min"]) & (lat < qm["lat_max"]))
        if not m.any():
            continue
        u = (lon[m] - qm["lon_min"]) / (qm["lon_max"] - qm["lon_min"])
        v = (qm["lat_max"] - lat[m]) / (qm["lat_max"] - qm["lat_min"])
        tq = qtex[q]
        qx = np.clip((u * (tq.shape[1] - 1)).astype(int), 0, tq.shape[1] - 1)
        qy = np.clip((v * (tq.shape[0] - 1)).astype(int), 0, tq.shape[0] - 1)
        mregion[m] = tq[qy, qx]
        valid |= m
    r_all = corr(top[valid], mregion[valid])
    check("top render reproduces the satellite imagery where visible",
          r_all > 0.8, f"r = {r_all:.4f} over {valid.mean():.2f} of frame")
    # ground areas under bright overlays (roofs): expect the imagery relation
    # to hold here too, though roads/water tint lower it somewhat
    ground = valid & (top.mean(2) < 170)
    r_ground = corr(top[ground], mregion[ground])
    check("ground-only pixels still match the imagery",
          r_ground > 0.75, f"r = {r_ground:.4f} over {ground.sum()} px")

    print("== oblique / street: sky top, content bottom ==")
    for f in ("02_sea_oblique.png", "03_city_aerial.png", "04_street_level.png"):
        im = np.asarray(Image.open(f"{OUTDIR}/{f}").convert("RGB"), np.float32)
        h = im.shape[0]
        sky = im[: h // 6]
        ground = im[-h // 3:]
        sky_rgb = sky.reshape(-1, 3).mean(0)
        if f == "04_street_level.png":
            # eye level: buildings dominate; expect SOME sky near the very top,
            # building variety mid-frame, road-like smoothness at the bottom
            top = im[: h // 12]
            rows = np.arange(h // 12)
            sky_row = (np.array([104, 152, 208]) * (1 - rows / h)[:, None]
                       + np.array([196, 214, 228]) * (rows / h)[:, None])
            d = np.abs(top.mean(2) - sky_row.mean(1)[:, None])
            check(f"{f}: some sky visible at very top",
                  (d < 25).mean() > 0.3, f"sky-like share {(d < 25).mean():.2f}")
            mid = im[int(h * 0.35): int(h * 0.65)]
            check(f"{f}: building variety mid-frame",
                  mid.mean(2).std() > 20, f"mid spatial std {mid.mean(2).std():.1f}")
            # v3 street camera (eye sampled from the draped road, not fixed
            # 1.9 m): the bottom third must show the road — a dark,
            # low-saturation asphalt band — and NO sky (the pre-v3 camera sat
            # ~8 m under the SRTM terrain and the bottom was an unreadable
            # smush that happened to look 'smooth').
            lum = ground.mean(2)
            asphalt = ((lum < 95) & (ground.max(2) - ground.min(2) < 30)).mean()
            skyish = (np.abs(ground - np.array([110.0, 160.2, 216.5]))
                      .mean(2) < 12).mean()
            check(f"{f}: road-like asphalt band at bottom",
                  asphalt > 0.05, f"asphalt share {asphalt:.3f}")
            check(f"{f}: no sky at the bottom (above-ground camera)",
                  skyish < 0.02, f"sky-like share {skyish:.3f}")
        else:
            # spatial smoothness: std of luminance, not cross-channel spread
            sky_spatial = sky.mean(2).std()
            ground_spatial = ground.mean(2).std()
            check(f"{f}: smooth blue sky at top",
                  sky_rgb[2] > sky_rgb[0] and sky_rgb.mean() > 150
                  and sky_spatial < 12,
                  f"RGB {sky_rgb.round(1)} spatial std {sky_spatial:.1f}")
            check(f"{f}: varied content at bottom",
                  ground_spatial > 15 and ground_spatial > 2 * sky_spatial,
                  f"ground spatial std {ground_spatial:.1f} vs sky {sky_spatial:.1f}")

    print("\nALL RENDER CHECKS:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
