"""Headless Blender smoke test for the game-1 toolchain.

Run via: tools\\blender.ps1 -b -P tools\\blender_smoke_test.py
Verifies the mission-critical pipeline steps:
  1. background mode + bundled Python run
  2. create a 2 x 2 x 2 m cube
  3. save a .blend file
  4. reopen the .blend and verify the object and its dimensions
  5. export glTF 2.0 (.glb) for Godot 4.7
Exits 1 on any failure.
"""
import bpy
import os
import sys

FAILURES = []


def check(condition, label):
    print(("PASS " if condition else "FAIL ") + label)
    if not condition:
        FAILURES.append(label)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.abspath(os.path.join(here, "..", "tests", "out", "blender_smoke"))
    os.makedirs(out_dir, exist_ok=True)

    # 1-2: empty scene, exact 2 m cube
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    obj = bpy.context.active_object
    obj.name = "SmokeCube"
    obj.dimensions = (2.0, 2.0, 2.0)
    bpy.context.view_layer.update()
    check(obj.name in bpy.data.objects, "cube created")
    check(all(abs(d - 2.0) < 1e-6 for d in obj.dimensions), "dimensions are exactly 2x2x2 m")

    # 3: save .blend
    blend_path = os.path.join(out_dir, "smoke_scene.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    check(os.path.isfile(blend_path) and os.path.getsize(blend_path) > 0, ".blend saved")

    # 4: reopen and verify
    bpy.ops.wm.read_factory_settings(use_empty=True)
    check("SmokeCube" not in bpy.data.objects, "scene actually empty before reopen")
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    check("SmokeCube" in bpy.data.objects, ".blend reopened with object")
    if "SmokeCube" in bpy.data.objects:
        check(all(abs(d - 2.0) < 1e-6 for d in bpy.data.objects["SmokeCube"].dimensions),
              "reopened dimensions still 2x2x2 m")

    # 5: GLB export for Godot
    glb_path = os.path.join(out_dir, "smoke_cube.glb")
    bpy.ops.export_scene.gltf(filepath=glb_path, use_selection=False, export_format="GLB")
    check(os.path.isfile(glb_path) and os.path.getsize(glb_path) > 0, ".glb exported")

    print("SMOKE_RESULT failures=%d" % len(FAILURES))
    if FAILURES:
        sys.exit(1)


main()
