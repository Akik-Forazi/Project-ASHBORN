#!/usr/bin/env python3
"""Minimal GLB reader/writer with numpy accessor support for surgical edits."""
import json
import struct

import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16,
      5125: np.uint32, 5126: np.float32}
CT_SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
NT = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def read_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, version, length = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67, "not a GLB"
    jlen, _ = struct.unpack_from("<II", data, 12)
    js = json.loads(data[20:20 + jlen])
    off = 20 + jlen + ((4 - jlen % 4) % 4)
    blen, _ = struct.unpack_from("<II", data, off)
    bin_data = data[off + 8: off + 8 + blen]
    declared = js["buffers"][0]["byteLength"]
    assert len(bin_data) >= declared, "BIN chunk shorter than buffer.byteLength"
    bin_data = bin_data[:declared]  # chunk may be 4-byte padded beyond byteLength
    return js, bin_data


def accessor_array(js, bin_data, acc_idx):
    acc = js["accessors"][acc_idx]
    bv = js["bufferViews"][acc["bufferView"]]
    base = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    n_comp = NT[acc["type"]]
    dtype = CT[acc["componentType"]]
    stride = bv.get("byteStride", 0) or n_comp * CT_SIZE[acc["componentType"]]
    assert stride == n_comp * CT_SIZE[acc["componentType"]], f"non-tight stride {stride}"
    count = acc["count"]
    arr = np.frombuffer(bin_data, dtype=dtype, count=count * n_comp, offset=base)
    return arr.reshape(count, n_comp)


def append_buffer_view(js, bin_parts, blob, align=4):
    """Append raw bytes as a new bufferView on buffer 0; returns its index."""
    pad = (-len(blob)) % align
    bin_parts.append(blob)
    if pad:
        bin_parts.append(b"\x00" * pad)
    byte_offset = js["buffers"][0]["byteLength"]
    js["buffers"][0]["byteLength"] += len(blob) + pad
    js["bufferViews"].append({"buffer": 0, "byteOffset": byte_offset,
                              "byteLength": len(blob)})
    return len(js["bufferViews"]) - 1


def write_glb(js, bin_parts, path):
    """Write JSON + concatenated bin parts as a GLB. bin_parts are raw bytes."""
    blob = b"".join(bin_parts)
    js["buffers"][0]["byteLength"] = len(blob)
    jtxt = json.dumps(js, separators=(",", ":")).encode("utf-8")
    # spec: JSON chunk padded with 0x20 spaces so its total length is 4-aligned;
    # the padding must be INSIDE chunk_length (trimesh assumes no post-chunk pad)
    jtxt += b" " * ((-len(jtxt)) % 4)
    bpad = (-len(blob)) % 4
    total = 12 + 8 + len(jtxt) + 8 + len(blob) + bpad
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(jtxt), 0x4E4F534A))
        f.write(jtxt)
        f.write(struct.pack("<II", len(blob) + bpad, 0x004E4942))
        f.write(blob + b"\x00" * bpad)
