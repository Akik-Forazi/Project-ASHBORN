#!/usr/bin/env python3
"""Engine-truth location plates for "The Walk" storyboard.

Renders the ACTUAL game map (game-1/assets/models/oido_realistic_map.glb)
via the CURRENT repo pipeline (game-1/tools/render_real_ground_previews.py,
v3 — elevation-aware street_camera) re-lit for blue-grey dawn: low eastern
sun, cool ambient, dawn sky, heavier mist.

NOTE: import the REPO tools module, not the stale sandbox copy in
scripts/ — the sandbox copy predates the v3 fix and puts the camera ~8 m
UNDER the SRTM terrain along Oido-ro (road surface there is y ~ 10 m),
rendering the underside of the ground ("inside-out" sky-below images).

Outputs (into the storyboard folder):
  eng_cam_01_street.png   — OTS walk camera on Oido-ro (panel 01 engine ref)
  eng_cam_02_approach.png — same street ~30 m back (panel 06 engine ref)

Prints the exact eye/target/fov for each camera so a Godot Camera3D can
reproduce the shot on the same GLB, same coordinates.
"""
import json
import sys

import numpy as np

TOOLS = ("/home/z/my-project/download/Project-ASHBORN/game-1/tools")
sys.path.insert(0, TOOLS)
import render_real_ground_previews as R  # noqa: E402

SB = ("/home/z/my-project/download/Project-ASHBORN/game-1/"
      "assets/storyboard/the_walk")

# --- dawn relight: override module globals BEFORE any render call ---
# (E1/E2 are precomputed at import time from SUN_TO, so recompute them too)
R.SUN_TO = np.array([0.82, 0.12, 0.34], np.float32)  # low sun, east-ish
R.SUN_TO /= np.linalg.norm(R.SUN_TO)
R.E1 = np.cross([0, 1, 0], R.SUN_TO)
R.E1 /= np.linalg.norm(R.E1)
R.E2 = np.cross(R.SUN_TO, R.E1)
R.AMBIENT = 0.52                                   # cool overcast dawn fill
R.SKY_TOP = np.array([98, 118, 140], np.float32)   # blue-grey zenith
R.SKY_HOR = np.array([164, 174, 184], np.float32)  # pale horizon
FOG = 4200.0                                       # morning mist


def main():
    layers = R.load_layers()
    sh = R.build_shadow(layers)
    layers_json = json.load(open(R.LAYERS_JSON))

    # v3 elevation-aware street camera on Oido-ro (eye = road + 1.7 m)
    eye, look = R.street_camera(layers_json, layers)
    eye = np.array(eye, np.float64)
    look = np.array(look, np.float64)
    fwd = look - eye
    fwd[1] = 0.0
    fwd /= np.linalg.norm(fwd)

    cams = [
        ("eng_cam_01_street", eye.copy(), look.copy()),
    ]
    # approach camera: 30 m back along the road — MUST re-sample the road
    # elevation there too (roads follow SRTM terrain; keeping the first
    # camera's y put this one under the surface again -> sky at bottom).
    # Also keep cam1's RELATIVE look offset (6.6 m ahead, +2.4 m up = ~20
    # deg up-tilt): aiming at cam1's distant target from here flattens the
    # tilt to ~4 deg and the flat-terrain band floats mid-frame again.
    e2 = eye - fwd * 30.0
    re2 = R._road_elev(layers, e2[0], e2[2])
    if re2 is not None:
        e2[1] = re2 + 1.7
    cams.append(("eng_cam_02_approach", e2, e2 + (look - eye)))
    for name, e, l in cams:
        print(f"render {name}: eye=({e[0]:.1f}, {e[1]:.2f}, {e[2]:.1f}) "
              f"target=({l[0]:.1f}, {l[1]:.2f}, {l[2]:.1f}) fov=68 "
              f"size=1344x768 fog={FOG:.0f}")
        R.render_ss(layers, tuple(e), tuple(l), 68.0, 1344, 768,
                    f"{SB}/{name}.png", sh, ss=1.5, fog_max=FOG)


if __name__ == "__main__":
    main()
