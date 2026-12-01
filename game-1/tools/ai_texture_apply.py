#!/usr/bin/env python3
"""Swap the procedural building textures in oido_realistic_map.glb for
AI-generated photoreal ones (v0.4.2 "real facade" pass).

Replaces the embedded PNG bytes for images named 'facade', 'roof' and
'concrete' with the files under assets/textures/ai/ (1024x1024, generated
with the z-ai image tool from orthographic Korean-building prompts).

Mechanics: the new bytes are appended as FRESH bufferViews and the image
entries are repointed — every existing bufferView/accessor keeps its
offset, so the satellite quadrants and all geometry stay byte-identical.
The old texture bytes remain in the blob unused (~0.5 MB, harmless).

Usage: python3 tools/ai_texture_apply.py
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb_io import append_buffer_view, read_glb, write_glb
from PIL import Image

GAME1 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # tools/ -> game-1/
GLB = f"{GAME1}/assets/models/oido_realistic_map.glb"
AI_DIR = f"{GAME1}/assets/textures/ai"
SWAPS = {
    "facade": f"{AI_DIR}/facade_kr_apartment.png",
    "roof": f"{AI_DIR}/roof_kr_flat.png",
    "concrete": f"{AI_DIR}/concrete_industrial.png",
}


def png_bytes(path):
    im = Image.open(path).convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return buf.getvalue(), im.size


def main():
    js, bin_data = read_glb(GLB)
    bin_parts = [bin_data]
    name_to_idx = {im.get("name"): i for i, im in enumerate(js.get("images", []))}
    for name, path in SWAPS.items():
        assert os.path.exists(path), f"missing generated texture {path}"
        raw, size = png_bytes(path)
        idx = name_to_idx.get(name)
        assert idx is not None, f"image {name!r} not found in GLB"
        im = js["images"][idx]
        assert im.get("mimeType") == "image/png", f"{name}: unexpected mime"
        old_bytes = js["bufferViews"][im["bufferView"]]["byteLength"]
        bv = append_buffer_view(js, bin_parts, raw, align=4)
        im["bufferView"] = bv
        print(f"  {name}: {old_bytes/1e6:.3f} MB procedural -> "
              f"{len(raw)/1e6:.2f} MB AI {size[0]}x{size[1]} (bufferView {bv})")
    write_glb(js, bin_parts, GLB)
    print("written", GLB, f"{os.path.getsize(GLB)/1e6:.1f} MB")


if __name__ == "__main__":
    main()
