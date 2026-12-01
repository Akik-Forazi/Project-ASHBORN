#!/usr/bin/env python3
"""Software-rasterized previews of oido_realistic_map.glb v2 (no GPU needed).

v2 upgrades (v1 drew flat mean colours — the "toy look"):
  - every layer samples its REAL material texture, perspective-correct,
    with REPEAT wrap and RGBA alpha (tree billboards, road markings)
  - sun shadow mapping: one orthographic depth pass (casters = buildings,
    parapets, trees, piers), per-pixel shadow test with normal offset;
    sun placed in the south-east sky so cast shadows point NW, matching
    the shadows baked into the Esri imagery
  - translucent roads/paths/water blend over the satellite photo
  - 1.5x supersampling (LANCZOS downsample) on perspective views
  - mild tone curve (gamma 0.95, saturation 1.12)

Renders 01_top / 02_sea_oblique / 03_city_aerial / 04_street_level.
The 01_top camera MUST stay (-3540, 12400, 0) -> (-3540, 0, 0), fov 44,
1240x998: verify_real_ground_renders.py reproduces it for its mosaic check.
"""
import io
import json
import os
import math
import sys

import numpy as np
from PIL import Image

from glb_io import accessor_array, read_glb

GAME1 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # tools/ -> game-1/
GLB = f"{GAME1}/assets/models/oido_realistic_map.glb"
LAYERS_JSON = f"{GAME1}/data/osm/oido_all_layers.json"
OUTDIR = f"{GAME1}/assets/previews/oido_realistic_map_views"

SKY_TOP = np.array([104, 152, 208], np.float32)
SKY_HOR = np.array([196, 214, 228], np.float32)
# direction TOWARD the sun: south-east, high (shadows cast to NW like the photo)
SUN_TO = np.array([0.45, 0.78, 0.42], np.float32)
SUN_TO /= np.linalg.norm(SUN_TO)
E1 = np.cross([0, 1, 0], SUN_TO)
E1 /= np.linalg.norm(E1)
E2 = np.cross(SUN_TO, E1)

FOG_MAX = 9000.0
SHADOW_RES = 4096
NORMAL_OFFSET = 5.0
AMBIENT = 0.45


class Layer:
    __slots__ = ("name", "mat", "V", "F", "tex", "texA", "alpha", "kind",
                 "UV", "casts", "mean", "normals")

    def __init__(self, name, mat, V, F, tex, texA, alpha, kind, UV, casts):
        self.name, self.mat, self.V, self.F = name, mat, V, F
        self.tex, self.texA, self.alpha, self.kind, self.UV = tex, texA, alpha, kind, UV
        self.casts = casts
        if tex is not None:
            self.mean = tex.reshape(-1, 3).mean(0)
        else:
            self.mean = np.array([175, 175, 175], np.float32)
        p0, p1, p2 = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
        n = np.cross(p1 - p0, p2 - p0)
        ln = np.linalg.norm(n, axis=1)
        self.normals = n / np.where(ln[:, None] == 0, 1.0, ln[:, None])


def load_layers():
    js, bin_data = read_glb(GLB)
    cache = {}

    def mat_texture(mat):
        pbr = mat.get("pbrMetallicRoughness", {})
        if "baseColorTexture" not in pbr:
            return None, None
        tex = js["textures"][pbr["baseColorTexture"]["index"]]
        img = js["images"][tex["source"]]
        key = img["bufferView"]
        if key not in cache:
            bv = js["bufferViews"][key]
            blob = bin_data[bv["byteOffset"]:bv["byteOffset"] + bv["byteLength"]]
            im = Image.open(io.BytesIO(blob))
            if im.mode == "RGBA":
                a = np.asarray(im, np.float32)
                cache[key] = (a[:, :, :3], a[:, :, 3])
            else:
                cache[key] = (np.asarray(im.convert("RGB"), np.float32), None)
        return cache[key]

    layers = []
    for node in js["nodes"]:
        nname = node.get("name", "?")
        mesh = js["meshes"][node["mesh"]]
        for prim in mesh.get("primitives", []):
            V = accessor_array(js, bin_data, prim["attributes"]["POSITION"]).astype(np.float64)
            F = accessor_array(js, bin_data, prim["indices"]).astype(np.int64).reshape(-1, 3)
            mat = js["materials"][prim.get("material", 0)]
            mname = mat.get("name", "?")
            tex, texA = mat_texture(mat)
            bf = mat.get("pbrMetallicRoughness", {}).get("baseColorFactor", [1, 1, 1, 1])
            alpha = float(bf[3])
            kind = ("water" if mname == "M_Real_Water"
                    else "terrain" if mname.startswith("M_Satellite") else "solid")
            UV = None
            if "TEXCOORD_0" in prim["attributes"]:
                UV = accessor_array(js, bin_data, prim["attributes"]["TEXCOORD_0"]).astype(np.float64)
            casts = nname.startswith(("BUILDINGS", "ROOF_PARAPETS", "TREES", "PIERS"))
            layers.append(Layer(f"{nname}/{mname}", mname, V, F, tex, texA, alpha,
                                kind, UV, casts))
            print(f"  layer {nname:16s} {mname:16s} tris={len(F):6d} kind={kind:7s} "
                  f"casts={int(casts)} alpha={alpha:.2f}"
                  + (" +texA" if texA is not None else ""))
    return layers


class Cam:
    def __init__(self, eye, target, fov_y_deg, W, H):
        self.eye = np.asarray(eye, np.float64)
        fwd = np.asarray(target, np.float64) - self.eye
        self.fwd = fwd / np.linalg.norm(fwd)
        world_up = (np.array([0.0, 1.0, 0.0]) if abs(self.fwd[1]) < 0.99
                    else np.array([0.0, 0.0, -1.0]))
        right = np.cross(self.fwd, world_up)
        self.right = right / np.linalg.norm(right)
        self.up = np.cross(self.right, self.fwd)
        self.f = (H / 2) / math.tan(math.radians(fov_y_deg) / 2)
        self.W, self.H = W, H

    def project(self, P):
        d = P - self.eye
        z = d @ self.fwd
        x = d @ self.right
        y = d @ self.up
        ok = z > 0.5
        z = np.where(ok, z, 1.0)
        sx = self.W / 2 + self.f * x / z
        sy = self.H / 2 - self.f * y / z
        return sx, sy, np.where(ok, z, -1.0)


# ---------------------------------------------------------------- shadows
def build_shadow(layers):
    casters = [l for l in layers if l.casts]
    pts = np.concatenate([l.V for l in casters])
    s1 = pts @ E1
    s2 = pts @ E2
    s1min, s1max = s1.min(), s1.max()
    s2min, s2max = s2.min(), s2.max()
    sx = (SHADOW_RES - 1) / (s1max - s1min)
    sy = (SHADOW_RES - 1) / (s2max - s2min)
    depth = np.full((SHADOW_RES, SHADOW_RES), -1e30, np.float32)
    n_cells = 0
    for l in casters:
        dp = l.V @ SUN_TO
        g = (l.V @ E1 - s1min) * sx
        h = (l.V @ E2 - s2min) * sy
        T = l.F
        gx, gy, gd = g[T], h[T], dp[T]
        vis = ~((gx.max(1) < 0) | (gx.min(1) > SHADOW_RES - 1)
                | (gy.max(1) < 0) | (gy.min(1) > SHADOW_RES - 1))
        for i in np.nonzero(vis)[0]:
            x0, x1, x2 = gx[i]
            y0, y1, y2 = gy[i]
            xmin = max(int(min(x0, x1, x2)), 0)
            xmax = min(math.ceil(max(x0, x1, x2)), SHADOW_RES)
            ymin = max(int(min(y0, y1, y2)), 0)
            ymax = min(math.ceil(max(y0, y1, y2)), SHADOW_RES)
            if xmin >= xmax or ymin >= ymax:
                continue
            yy, xx = np.mgrid[ymin:ymax, xmin:xmax].astype(np.float32)
            ex, ey = xx - x0, yy - y0
            A = ((x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0))
            if abs(A) < 1e-9:
                continue
            l1 = (ex * (y2 - y0) - ey * (x2 - x0)) / A
            l2 = ((x1 - x0) * ey - (y1 - y0) * ex) / A
            l0 = 1.0 - l1 - l2
            okm = (l0 >= -1e-4) & (l1 >= -1e-4) & (l2 >= -1e-4)
            if not okm.any():
                continue
            r = yy[okm].astype(int)
            c = xx[okm].astype(int)
            dpv = l0[okm] * gd[i, 0] + l1[okm] * gd[i, 1] + l2[okm] * gd[i, 2]
            cur = depth[r, c]
            m = dpv > cur
            if m.any():
                depth[r[m], c[m]] = dpv[m]
                n_cells += int(m.sum())
    print(f"  shadow map: {n_cells} cells written, "
          f"texel = {((s1max - s1min) + (s2max - s2min)) / 2 / SHADOW_RES:.1f} m")
    return {"depth": depth, "s1min": s1min, "sx": sx, "s2min": s2min, "sy": sy}


def shadow_test(sh, wp, nrm):
    """wp (n,3) world points, nrm (n,3) offsets; returns lit fraction (n,)."""
    p = wp + nrm * NORMAL_OFFSET
    s1 = p @ E1
    s2 = p @ E2
    gx = np.clip(((s1 - sh["s1min"]) * sh["sx"]).astype(int), 0, SHADOW_RES - 1)
    gy = np.clip(((s2 - sh["s2min"]) * sh["sy"]).astype(int), 0, SHADOW_RES - 1)
    dp = p @ SUN_TO
    return (dp >= sh["depth"][gy, gx] - 1e-6).astype(np.float32)


# ---------------------------------------------------------------- render
def draw_layer(layer, cam, img, zbuf, sh, fog_scale):
    W, H = cam.W, cam.H
    sx, sy, z = cam.project(layer.V)
    T = layer.F
    xs, ys, zs = sx[T], sy[T], z[T]
    vis = (zs > 0).all(1) & (zs < FOG_MAX * 2).all(1)
    vis &= ~((xs.max(1) < 0) | (xs.min(1) > W) | (ys.max(1) < 0) | (ys.min(1) > H))
    area = ((xs[:, 1] - xs[:, 0]) * (ys[:, 2] - ys[:, 0])
            - (xs[:, 2] - xs[:, 0]) * (ys[:, 1] - ys[:, 0]))
    vis &= np.abs(area) > 1e-9
    idx = np.nonzero(vis)[0]
    tex = layer.tex
    texA = layer.texA
    UV = layer.UV
    tw = tex.shape[1] if tex is not None else 0
    th = tex.shape[0] if tex is not None else 0
    blend = layer.alpha < 1.0 or texA is not None
    kind = layer.kind
    normals = layer.normals

    for i in idx:
        x0, x1, x2 = xs[i]
        y0, y1, y2 = ys[i]
        xmin = max(int(min(x0, x1, x2)), 0)
        xmax = min(math.ceil(max(x0, x1, x2)), W)
        ymin = max(int(min(y0, y1, y2)), 0)
        ymax = min(math.ceil(max(y0, y1, y2)), H)
        if xmin >= xmax or ymin >= ymax:
            continue
        yy, xx = np.mgrid[ymin:ymax, xmin:xmax].astype(np.float32)
        ex, ey = xx - x0, yy - y0
        A = area[i]
        l1 = (ex * (y2 - y0) - ey * (x2 - x0)) / A
        l2 = ((x1 - x0) * ey - (y1 - y0) * ex) / A
        l0 = 1.0 - l1 - l2
        okm = (l0 >= -1e-4) & (l1 >= -1e-4) & (l2 >= -1e-4)
        if not okm.any():
            continue
        r, c = yy[okm].astype(int), xx[okm].astype(int)
        a0, a1, a2 = l0[okm], l1[okm], l2[okm]
        zf = a0 * zs[i, 0] + a1 * zs[i, 1] + a2 * zs[i, 2]
        nearer = zf < zbuf[r, c]
        if not nearer.any():
            continue
        r, c, zf = r[nearer], c[nearer], zf[nearer]
        a0, a1, a2 = a0[nearer], a1[nearer], a2[nearer]

        apx = None
        if tex is not None and UV is not None:
            iz = a0 / zs[i, 0] + a1 / zs[i, 1] + a2 / zs[i, 2]
            u = (a0 * UV[T[i, 0], 0] / zs[i, 0]
                 + a1 * UV[T[i, 1], 0] / zs[i, 1]
                 + a2 * UV[T[i, 2], 0] / zs[i, 2]) / iz
            v = (a0 * UV[T[i, 0], 1] / zs[i, 0]
                 + a1 * UV[T[i, 1], 1] / zs[i, 1]
                 + a2 * UV[T[i, 2], 1] / zs[i, 2]) / iz
            u -= np.floor(u)
            v -= np.floor(v)
            px = np.clip((u * (tw - 1)).astype(int), 0, tw - 1)
            py = np.clip((v * (th - 1)).astype(int), 0, th - 1)
            rgb = tex[py, px]
            if texA is not None:
                apx = texA[py, px] / 255.0
        else:
            rgb = np.tile(layer.mean, (len(r), 1))

        # world point + shading
        v0, v1, v2 = layer.V[T[i, 0]], layer.V[T[i, 1]], layer.V[T[i, 2]]
        wp = a0[:, None] * v0 + a1[:, None] * v1 + a2[:, None] * v2
        if kind == "terrain":
            nrm = np.tile([0.0, 1.0, 0.0], (len(r), 1))
            lit = shadow_test(sh, wp, nrm)
            shade = 0.62 + 0.38 * lit
            rgb = rgb * shade[:, None]
        elif kind == "water":
            pass  # translucent, unlit
        else:
            n = normals[i]
            ndl = max(0.0, float(n @ SUN_TO))
            nrm = np.tile(n, (len(r), 1))
            lit = shadow_test(sh, wp, nrm)
            shade = AMBIENT + (1.0 - AMBIENT) * ndl * lit
            rgb = rgb * shade[:, None]

        fog = np.clip(zf * fog_scale, 0, 0.85)[:, None]
        rgb = rgb * (1 - fog) + SKY_HOR[None, :] * fog

        if blend:
            if apx is None:
                a_eff = np.full(len(r), layer.alpha, np.float32)
            else:
                a_eff = layer.alpha * apx
            old = img[r, c]
            img[r, c] = rgb * a_eff[:, None] + old * (1 - a_eff[:, None])
            zbuf[r, c] = zf
        else:
            img[r, c] = rgb
            zbuf[r, c] = zf


def render_ss(layers, eye, target, fov, W, H, path, sh, ss, fog_max=FOG_MAX):
    cam = Cam(eye, target, fov, int(W * ss), int(H * ss))
    img = np.zeros((cam.H, cam.W, 3), np.float32)
    zbuf = np.full((cam.H, cam.W), 1e30, np.float32)
    sky = np.linspace(1, 0, cam.H)[:, None]
    img[:] = (SKY_TOP[None, None, :] * sky[:, :, None]
              + SKY_HOR[None, None, :] * (1 - sky)[:, :, None])

    opaque = [l for l in layers if l.alpha == 1.0 and l.texA is None]
    trans = [l for l in layers if not (l.alpha == 1.0 and l.texA is None)]
    for layer in opaque:
        draw_layer(layer, cam, img, zbuf, sh, 1.0 / fog_max)
    trans.sort(key=lambda l: -np.linalg.norm(l.V.mean(0) - cam.eye))
    for layer in trans:
        draw_layer(layer, cam, img, zbuf, sh, 1.0 / fog_max)

    lum = img.mean(2, keepdims=True)
    img = lum + (img - lum) * 1.12
    img = 255.0 * np.clip(img / 255.0, 0, 1) ** 0.95
    im = Image.fromarray(img.astype(np.uint8))
    if ss != 1.0:
        im = im.resize((W, H), Image.LANCZOS)
    im.save(path)
    print("saved", path)


def _road_elev(layers, x, z, r=40.0):
    """Median elevation of the draped road vertices within r metres (plan
    view). The road ribbons follow the SRTM terrain, so this is the ground
    height at (x, z) — the SRTM grid itself is ~55 m coarse."""
    ys = [l.V[np.linalg.norm(l.V[:, [0, 2]] - np.array([x, z]), axis=1) < r, 1]
          for l in layers if l.name.startswith("ROADS")]
    ys = [y for y in ys if len(y)]
    if not ys:
        return None
    return float(np.median(np.concatenate(ys)))


def street_camera(layers_json, layers):
    """Eye-level camera on Oido-ro, on the segment closest to the building
    cluster (the first pass at a canyon pick landed in the greenhouse fields
    of east Oido — bright satellite fields, no street walls).

    v3: the eye and target heights are sampled from the draped roads.
    The original fixed 1.9 m / 3.0 m put the camera ~8 m UNDER the SRTM
    terrain along Oido-ro (road surface there is y ~ 10 m), so the render
    showed the double-sided underside of the ground — 'inside-out'."""
    bcent = np.array([np.mean(w["coords"], axis=0)
                      for w in layers_json["categories"]["building"]]).mean(0)
    best, best_d = None, 1e30
    for hw in layers_json["categories"]["highway"]:
        if hw["tags"].get("name:en") != "Oido-ro":
            continue
        pts = np.asarray(hw["coords"], np.float64)
        for j in range(len(pts) - 1):
            mid = (pts[j] + pts[j + 1]) / 2
            p = np.array([mid[0], 1.9, -mid[1]])
            d = np.linalg.norm(p[[0, 2]] - np.array([bcent[0], -bcent[1]]))
            if d < best_d and d > 25:
                k = min(j + 3, len(pts) - 1)
                best, best_d = (p, np.array([pts[k][0], 3.0, -pts[k][1]])), d
    if best is None:
        best = (np.array([-3500, 1.9, 300]), np.array([-3450, 3.0, -300]))
    eye, look = best
    re_eye = _road_elev(layers, eye[0], eye[2])
    re_look = _road_elev(layers, look[0], look[2], r=120.0)
    if re_eye is not None:
        eye[1] = re_eye + 1.7          # eye height above the road surface
    if re_look is not None:
        look[1] = re_look + 4.0        # aim slightly above the road ahead
    elif re_eye is not None:
        look[1] = eye[1] + 0.5
    print(f"street camera on Oido-ro at {eye.round(1)} "
          f"(eye y={eye[1]:.1f}, road y={re_eye if re_eye is not None else float('nan'):.1f}, "
          f"{best_d:.0f} m from building cluster centre)")
    return eye, look


def main():
    import os
    os.makedirs(OUTDIR, exist_ok=True)
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    layers = load_layers()
    layers_json = json.load(open(LAYERS_JSON))
    sh = build_shadow(layers)

    if which in ("all", "top"):
        # 01 top: whole DEM area, north up, no fog, map fills frame (camera fixed)
        render_ss(layers, (-3540, 12400, 0), (-3540, 0, 0), 44.0, 1240, 998,
                  f"{OUTDIR}/01_top.png", sh, ss=1.0, fog_max=1e12)
    if which in ("all", "sea"):
        # 02 sea oblique: over the West Sea looking east at the city
        render_ss(layers, (-7500, 620, 900), (-3200, 20, -350), 55.0, 1240, 860,
                  f"{OUTDIR}/02_sea_oblique.png", sh, ss=1.5)
    if which in ("all", "city"):
        # 03 city aerial: low oblique over the built-up core
        render_ss(layers, (-3000, 240, 1600), (-3700, 15, -450), 62.0, 1240, 860,
                  f"{OUTDIR}/03_city_aerial.png", sh, ss=1.5)
    if which in ("all", "street"):
        # 04 street level on Oido-ro near the built-up core
        eye, look = street_camera(layers_json, layers)
        render_ss(layers, eye, look, 68.0, 1240, 860,
                  f"{OUTDIR}/04_street_level.png", sh, ss=2.0)


if __name__ == "__main__":
    main()
