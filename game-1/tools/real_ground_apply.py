#!/usr/bin/env python3
"""Stage 6b — apply: rebuild oido_realistic_map.glb from oido_final_map.glb
with z=17 satellite ground as 4 quadrant terrain meshes.

Verified mapping chain (real_ground_verify.py, ALL CHECKS PASS):
  glTF x = east metres, glTF z = -north metres, y = elevation
  lon = 126.74 + x / 88499.0987, lat = 37.345 - z / 110540.0

Edits vs the original:
  1. TERRAIN_SRTM -> 4 quadrant meshes TERRAIN_SRTM_Q{0..3}, each with its
     own z=17 Esri World Imagery JPEG (~0.95 m/px, <=8192px per texture).
     Terrain quads are disconnected (4 verts per quad, none shared), so
     per-triangle centroid assignment introduces no seams.
  2. LANDUSE_* nodes/meshes removed (procedural patches would cover the photo).
  3. Water alpha 0.60 BLEND (real tidal flats/water colours show through);
     roads/paths translucent (0.62 / 0.55) so the photo's real asphalt shows.
"""
import json
import os
import sys

import numpy as np

from glb_io import CT, append_buffer_view, accessor_array, read_glb, write_glb

GAME1 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # tools/ -> game-1/
SRC = f"{GAME1}/assets/models/oido_final_map.glb"
OUT = f"{GAME1}/assets/models/oido_realistic_map.glb"
META = os.path.join(GAME1, "assets/textures/oido_satellite_z17_meta.json")

LON0, LAT0 = 126.74, 37.345
MPLON, MPLAT = 88499.09869941925, 110540.0
QUAD_ORDER = ["q0", "q1", "q2", "q3"]

WATER_ALPHA = 0.60
ROAD_ALPHA = 0.62
PATH_ALPHA = 0.55


def main():
    js, bin_data = read_glb(SRC)
    meta = json.load(open(META))
    parts = [bin_data]

    node_by_name = {n.get("name", ""): i for i, n in enumerate(js["nodes"])}
    terr_node = node_by_name["TERRAIN_SRTM"]
    terr_mesh_idx = js["nodes"][terr_node]["mesh"]
    prim = js["meshes"][terr_mesh_idx]["primitives"][0]
    pos_acc, nrm_acc, idx_acc = (prim["attributes"]["POSITION"],
                                 prim["attributes"]["NORMAL"], prim["indices"])
    V = accessor_array(js, bin_data, pos_acc).astype(np.float64)
    N = accessor_array(js, bin_data, nrm_acc).astype(np.float32)
    F = accessor_array(js, bin_data, idx_acc).astype(np.int64).reshape(-1, 3)
    print(f"terrain: {len(V)} verts, {len(F)} tris "
          f"({len(V)/len(F):.2f} verts/tri — disconnected quads)")

    lon = LON0 + V[:, 0] / MPLON
    lat = LAT0 - V[:, 2] / MPLAT
    # per-triangle quadrant from centroid
    centroids = np.stack([(lon[F[:, 0]] + lon[F[:, 1]] + lon[F[:, 2]]) / 3.0,
                          (lat[F[:, 0]] + lat[F[:, 1]] + lat[F[:, 2]]) / 3.0], 1)
    qassign = np.full(len(F), -1)
    for qi, q in enumerate(QUAD_ORDER):
        qm = meta["quadrants"][q]
        m = ((centroids[:, 0] >= qm["lon_min"]) & (centroids[:, 0] < qm["lon_max"])
             & (centroids[:, 1] >= qm["lat_min"]) & (centroids[:, 1] < qm["lat_max"]))
        qassign[m] = qi
    assert (qassign >= 0).all(), "triangles outside all quadrants"
    print("tris per quadrant:", [int((qassign == i).sum()) for i in range(4)])

    def acc_append(arr, ctype, atype, minmax=True):
        data = arr.astype(CT[ctype]).tobytes()
        bv = append_buffer_view(js, parts, data, align=4)
        acc = {"bufferView": bv, "componentType": ctype,
               "count": len(arr), "type": atype}
        if minmax:
            if arr.ndim == 1:
                acc["min"] = [float(arr.min())]; acc["max"] = [float(arr.max())]
            else:
                acc["min"] = [float(arr[:, i].min()) for i in range(arr.shape[1])]
                acc["max"] = [float(arr[:, i].max()) for i in range(arr.shape[1])]
        js["accessors"].append(acc)
        return len(js["accessors"]) - 1

    new_nodes = []
    for qi, q in enumerate(QUAD_ORDER):
        qm = meta["quadrants"][q]
        Fsub = F[qassign == qi]
        vids = np.unique(Fsub)
        vmap = np.full(len(V), -1, np.int64)
        vmap[vids] = np.arange(len(vids))
        Flocal = vmap[Fsub]
        assert len(vids) < 65536, f"quadrant {q} exceeds uint16 indices"
        Psub = V[vids]
        lon_s = LON0 + Psub[:, 0] / MPLON
        lat_s = LAT0 - Psub[:, 2] / MPLAT
        u = (lon_s - qm["lon_min"]) / (qm["lon_max"] - qm["lon_min"])
        v = (qm["lat_max"] - lat_s) / (qm["lat_max"] - qm["lat_min"])
        UV = np.stack([u, v], 1)
        print(f"{q}: {len(vids)} verts, {len(Fsub)} tris, "
              f"UV u {u.min():+.4f}..{u.max():+.4f} v {v.min():+.4f}..{v.max():+.4f}")

        # image/texture/material
        jpeg = open(f"{GAME1}/assets/textures/oido_satellite_z17_{q}.jpg", "rb").read()
        img_bv = append_buffer_view(js, parts, jpeg, align=4)
        js["images"].append({"mimeType": "image/jpeg", "bufferView": img_bv})
        img_idx = len(js["images"]) - 1
        js.setdefault("samplers", []).append(
            {"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071})
        sampler_idx = len(js["samplers"]) - 1
        js["textures"].append({"sampler": sampler_idx, "source": img_idx})
        tex_idx = len(js["textures"]) - 1
        js["materials"].append({
            "doubleSided": True, "name": f"M_Satellite_{q}",
            "pbrMetallicRoughness": {"baseColorTexture": {"index": tex_idx},
                                      "metallicFactor": 0.0, "roughnessFactor": 0.9},
        })
        mat_idx = len(js["materials"]) - 1

        mesh = {"name": f"TERRAIN_{q}", "primitives": [{
            "attributes": {"POSITION": acc_append(Psub, 5126, "VEC3"),
                           "NORMAL": acc_append(N[vids], 5126, "VEC3"),
                           "TEXCOORD_0": acc_append(UV, 5126, "VEC2")},
            "indices": acc_append(Flocal.reshape(-1), 5123, "SCALAR", minmax=False),
            "material": mat_idx}]}
        js["meshes"].append(mesh)
        js["nodes"].append({"mesh": len(js["meshes"]) - 1, "name": f"TERRAIN_SRTM_{q}"})
        new_nodes.append(len(js["nodes"]) - 1)

    # ---- remove LANDUSE + original terrain, remap every reference ----------
    drop_nodes = [i for i, n in enumerate(js["nodes"])
                  if n.get("name", "").startswith("LANDUSE") or i == terr_node]
    drop_meshes = {js["nodes"][i]["mesh"] for i in drop_nodes}
    drop_nodes_s, drop_meshes_s = set(drop_nodes), set(drop_meshes)

    def remap(old, dropped):
        return old - sum(1 for d in dropped if d < old)

    kept_nodes = [n for i, n in enumerate(js["nodes"]) if i not in drop_nodes_s]
    for n in kept_nodes:
        n["mesh"] = remap(n["mesh"], drop_meshes_s)
    scene_node_refs = [remap(i, drop_nodes_s)
                       for i in js["scenes"][0]["nodes"] if i not in drop_nodes_s]
    scene_node_refs += [remap(i, drop_nodes_s) for i in new_nodes]
    js["scenes"][0]["nodes"] = scene_node_refs
    js["nodes"] = kept_nodes
    js["meshes"] = [m for i, m in enumerate(js["meshes"]) if i not in drop_meshes_s]
    print(f"nodes {len(js['nodes'])} (was 16+4), meshes {len(js['meshes'])} (was 16+4)")

    # ---- water / roads / paths translucency --------------------------------
    for m in js["materials"]:
        nm = m.get("name", "")
        if nm == "M_Real_Water":
            m["alphaMode"] = "BLEND"
            m.setdefault("pbrMetallicRoughness", {})["baseColorFactor"] = \
                [1.0, 1.0, 1.0, WATER_ALPHA]
        elif nm in ("M_Road_Major", "M_Road_Minor"):
            m["alphaMode"] = "BLEND"
            m.setdefault("pbrMetallicRoughness", {})["baseColorFactor"] = \
                [1.0, 1.0, 1.0, ROAD_ALPHA]
        elif nm == "M_Path":
            m["alphaMode"] = "BLEND"
            m.setdefault("pbrMetallicRoughness", {})["baseColorFactor"] = \
                [1.0, 1.0, 1.0, PATH_ALPHA]
    print(f"water {WATER_ALPHA}, roads {ROAD_ALPHA}, paths {PATH_ALPHA} (BLEND)")

    write_glb(js, parts, OUT)
    import os
    print(f"saved {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
