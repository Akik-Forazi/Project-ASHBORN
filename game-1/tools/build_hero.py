"""Build the Oido hero area in Blender from real OSM footprints.

Reads data/osm/oido_all_layers.json, keeps every building exactly where OSM
says it is, and rebuilds it with real facade depth, balconies, roof detail,
Korean signage and street furniture. Exports a GLB plus review renders.

Usage (headless):
    blender -b --factory-startup --python tools/build_hero.py -- [options]

Options:
    --radius 600      hero radius in metres (default 600)
    --out assets/models/oido_hero_map.glb
    --blend assets/blender/oido_hero_map.blend
    --no-render       skip review renders
    --only hero|mid|far|street   build a single group (debug)
"""
import bpy
import json
import math
import os
import random
import sys
from mathutils import Vector

# --------------------------------------------------------------------------
# args
# --------------------------------------------------------------------------
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default):
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return argv[i + 1]
    return default


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "osm", "oido_all_layers.json")
TEX = os.path.join(ROOT, "assets", "textures", "generated")
PBR = os.path.join(ROOT, "assets", "pbr")
OUT_GLB = os.path.join(ROOT, arg("--out", "assets/models/oido_hero_map.glb"))
OUT_BLEND = os.path.join(ROOT, arg("--blend", "assets/blender/oido_hero_map.blend"))
PREV = os.path.join(ROOT, "assets", "previews", "oido_hero_views")
RADIUS = float(arg("--radius", "600"))
DO_RENDER = "--no-render" not in argv
ONLY = arg("--only", "all")

# Hero centre in OSM metres (x=east, y=north) - the mixed-use cluster
HERO = (-1500.0, 1000.0)

os.makedirs(os.path.dirname(OUT_GLB), exist_ok=True)
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
os.makedirs(PREV, exist_ok=True)

RNG = random.Random(20261126)

print("=" * 70)
print("OIDO HERO BUILD")
print(f"  data    {DATA}")
print(f"  radius  {RADIUS} m around {HERO}")
print(f"  out     {OUT_GLB}")
print("=" * 70)

# --------------------------------------------------------------------------
# scene reset
# --------------------------------------------------------------------------
bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
sc = bpy.context.scene
sc.name = "OIDO_HERO"
sc.unit_settings.system = "METRIC"
sc.unit_settings.scale_length = 1.0

# --------------------------------------------------------------------------
# materials
# --------------------------------------------------------------------------
MAT = {}


def tex_image(path, non_color=False):
    if not os.path.exists(path):
        return None
    img = bpy.data.images.load(path, check_existing=True)
    if non_color:
        img.colorspace_settings.name = "Non-Color"
    return img


def pbr_mat(name, diff, nor=None, rough=None, ao=None, base=(0.6, 0.6, 0.6, 1),
            rough_val=0.7, metal=0.0, emission=None, emit_strength=0.0,
            uv_scale=1.0, alpha=None):
    """Build a Principled material with optional PBR maps and a UV scale node."""
    if name in MAT:
        return MAT[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = base
    b.inputs["Roughness"].default_value = rough_val
    b.inputs["Metallic"].default_value = metal

    need_uv = uv_scale != 1.0 or any(
        os.path.exists(os.path.join(TEX, f)) for f in (diff, nor, rough) if f)
    uv_node = None
    if need_uv:
        uv_node = nt.nodes.new("ShaderNodeUVMap")
        uv_node.uv_map = "UVMap"
        if uv_scale != 1.0:
            mapping = nt.nodes.new("ShaderNodeMapping")
            mapping.inputs["Scale"].default_value = (uv_scale, uv_scale, 1.0)
            nt.links.new(uv_node.outputs["UV"], mapping.inputs["Vector"])
            uv_out = mapping.outputs["Vector"]
        else:
            uv_out = uv_node.outputs["UV"]

    if diff:
        p = os.path.join(TEX, diff)
        if os.path.exists(p):
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = tex_image(p)
            if uv_out:
                nt.links.new(uv_out, t.inputs["Vector"])
            nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if nor:
        p = os.path.join(TEX, nor)
        if os.path.exists(p):
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = tex_image(p, non_color=True)
            if uv_out:
                nt.links.new(uv_out, t.inputs["Vector"])
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nm.inputs["Strength"].default_value = 1.0
            nt.links.new(t.outputs["Color"], nm.inputs["Color"])
            nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    if rough:
        p = os.path.join(TEX, rough)
        if os.path.exists(p):
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = tex_image(p, non_color=True)
            if uv_out:
                nt.links.new(uv_out, t.inputs["Vector"])
            nt.links.new(t.outputs["Color"], b.inputs["Roughness"])
    if emission is not None:
        b.inputs["Emission Color"].default_value = emission
        b.inputs["Emission Strength"].default_value = emit_strength
    if alpha is not None:
        b.inputs["Alpha"].default_value = alpha
        m.blend_method = "BLEND"
    MAT[name] = m
    return m


# --- wall / facade materials ---------------------------------------------
for i, tint in enumerate([(0.86, 0.85, 0.82), (0.80, 0.79, 0.76),
                          (0.90, 0.88, 0.84), (0.76, 0.77, 0.78)]):
    pbr_mat(f"APT_{i}", f"facade_apt_{i:02d}_diff.png", f"facade_apt_{i:02d}_nor.png",
            f"facade_apt_{i:02d}_rough.png", rough_val=0.66, uv_scale=1.0)

for i, tint in enumerate([(0.80, 0.79, 0.77), (0.72, 0.71, 0.69), (0.86, 0.84, 0.80)]):
    pbr_mat(f"CONC_{i}", f"wall_concrete_{i:02d}_diff.png",
            f"wall_concrete_{i:02d}_nor.png", f"wall_concrete_{i:02d}_rough.png",
            rough_val=0.86, uv_scale=1.0)

for i in range(2):
    pbr_mat(f"BLOCK_{i}", f"wall_block_{i:02d}_diff.png", f"wall_block_{i:02d}_nor.png",
            f"wall_block_{i:02d}_rough.png", rough_val=0.88, uv_scale=1.0)

pbr_mat("BRICK", "wall_brick_00_diff.png", "wall_brick_00_nor.png",
        "wall_brick_00_rough.png", rough_val=0.90)

# --- ground ---------------------------------------------------------------
pbr_mat("ASPHALT", "asphalt_00_diff.png", "asphalt_00_nor.png",
        "asphalt_00_rough.png", rough_val=0.90, uv_scale=1.0)
pbr_mat("PAVE", "pavement_00_diff.png", "pavement_00_nor.png",
        "pavement_00_rough.png", rough_val=0.84)
pbr_mat("GRASS", "grass_ground_diff.jpg", "grass_ground_nor.jpg",
        "grass_ground_rough.png", base=(0.20, 0.30, 0.16, 1), rough_val=0.95)
pbr_mat("DIRT", "concrete_block_wall_02_diff.jpg", None, None,
        base=(0.42, 0.40, 0.36, 1), rough_val=0.95)

# --- roof / metal ---------------------------------------------------------
for i in range(3):
    pbr_mat(f"ROOF_{i}", f"roof_{i:02d}_diff.png", f"roof_{i:02d}_nor.png",
            f"roof_{i:02d}_rough.png", rough_val=0.92)
pbr_mat("METAL", "metal_plate_02_diff.jpg", "metal_plate_02_nor.jpg",
        "metal_plate_02_rough.png", rough_val=0.55, metal=0.6)

# --- signs ----------------------------------------------------------------
SIGN_MATS = []
for i in range(12):
    SIGN_MATS.append(pbr_mat(f"SIGN_{i}", f"sign_{i:02d}_diff.png",
                             f"sign_{i:02d}_nor.png", f"sign_{i:02d}_rough.png",
                             rough_val=0.34, emission=(1, 1, 1, 1), emit_strength=0.35))
VSIGN_MATS = []
for i in range(6):
    VSIGN_MATS.append(pbr_mat(f"VSIGN_{i}", f"vsign_{i:02d}_diff.png",
                              f"vsign_{i:02d}_nor.png", f"vsign_{i:02d}_rough.png",
                              rough_val=0.30, emission=(1, 1, 1, 1), emit_strength=0.55))
AWNING_MATS = []
for i in range(4):
    AWNING_MATS.append(pbr_mat(f"AWNING_{i}", f"awning_{i:02d}_diff.png",
                               f"awning_{i:02d}_nor.png", f"awning_{i:02d}_rough.png",
                               rough_val=0.62))
SHUTTER_MATS = []
for i in range(3):
    SHUTTER_MATS.append(pbr_mat(f"SHUTTER_{i}", f"shutter_{i:02d}_diff.png",
                                f"shutter_{i:02d}_nor.png", f"shutter_{i:02d}_rough.png",
                                rough_val=0.55, metal=0.55))
SHOPFRONT_MATS = []
for i in range(6):
    SHOPFRONT_MATS.append(pbr_mat(f"SHOP_{i}", f"shopfront_{i:02d}_diff.png",
                                  f"shopfront_{i:02d}_nor.png",
                                  f"shopfront_{i:02d}_rough.png",
                                  rough_val=0.30, metal=0.10))

# flat utility materials
def flat(name, color, rough=0.7, metal=0.0):
    return pbr_mat(name, None, None, None, base=color, rough_val=rough, metal=metal)


flat("GLASS", (0.10, 0.14, 0.18, 1), 0.12, 0.5)
flat("GLASS_LIT", (0.95, 0.82, 0.60, 1), 0.30, 0.0)
MAT["GLASS_LIT"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.78, 0.45, 1)
MAT["GLASS_LIT"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.2
flat("FRAME", (0.14, 0.15, 0.16, 1), 0.55, 0.3)
flat("WHITE_PAINT", (0.88, 0.88, 0.86, 1), 0.70)
flat("BLACK", (0.05, 0.05, 0.05, 1), 0.60)
flat("RUBBER", (0.07, 0.07, 0.07, 1), 0.90)
flat("CONC_DETAIL", (0.62, 0.62, 0.63, 1), 0.88)
flat("RUST", (0.36, 0.20, 0.12, 1), 0.85)
flat("GREEN_BIN", (0.14, 0.32, 0.18, 1), 0.60)
flat("YELLOW_PAINT", (0.85, 0.70, 0.10, 1), 0.65)
flat("ROAD_WHITE", (0.90, 0.90, 0.86, 1), 0.75)
flat("ROAD_YELLOW", (0.88, 0.72, 0.12, 1), 0.75)
flat("WATER", (0.05, 0.14, 0.20, 1), 0.08, 0.2)
flat("TRUNK", (0.22, 0.16, 0.11, 1), 0.95)
flat("LEAF", (0.14, 0.30, 0.12, 1), 0.92)
flat("LEAF2", (0.20, 0.38, 0.16, 1), 0.92)

# --------------------------------------------------------------------------
# geometry accumulation (one mesh per material -> few draw calls)
# --------------------------------------------------------------------------
BUCKETS = {}


def bucket(mat):
    key = mat.name
    if key not in BUCKETS:
        BUCKETS[key] = {"mat": mat, "verts": [], "faces": [], "uvs": []}
    return BUCKETS[key]


def add_quad(b, p0, p1, p2, p3, uv=None):
    base = len(b["verts"])
    b["verts"].extend([p0, p1, p2, p3])
    b["faces"].append((base, base + 1, base + 2, base + 3))
    if uv is None:
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    b["uvs"].extend(uv)


def add_box(b, cx, cy, cz, sx, sy, sz, yaw=0.0, uv_scale=1.0, skip_bottom=True):
    """Axis box with optional yaw. UVs are world-scaled so texture size is stable."""
    cs, sn = math.cos(yaw), math.sin(yaw)
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    corners = []
    for dx, dy, dz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                       (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
        x = cx + dx * hx * cs - dy * hy * sn
        y = cy + dx * hx * sn + dy * hy * cs
        corners.append((x, y, cz + dz * hz))

    def uvw(a, b_):
        # planar UV from the two in-plane axes, scaled to metres
        return (a * uv_scale, b_ * uv_scale)

    # bottom
    if not skip_bottom:
        add_quad(b, corners[0], corners[3], corners[2], corners[1],
                 [uvw(0, 0), uvw(sx, 0), uvw(sx, sy), uvw(0, sy)])
    # top
    add_quad(b, corners[4], corners[5], corners[6], corners[7],
             [uvw(0, 0), uvw(sx, 0), uvw(sx, sy), uvw(0, sy)])
    # sides: -Y, +X, +Y, -X
    add_quad(b, corners[0], corners[1], corners[5], corners[4],
             [uvw(0, 0), uvw(sx, 0), uvw(sx, sz), uvw(0, sz)])
    add_quad(b, corners[1], corners[2], corners[6], corners[5],
             [uvw(0, 0), uvw(sy, 0), uvw(sy, sz), uvw(0, sz)])
    add_quad(b, corners[2], corners[3], corners[7], corners[6],
             [uvw(0, 0), uvw(sx, 0), uvw(sx, sz), uvw(0, sz)])
    add_quad(b, corners[3], corners[0], corners[4], corners[7],
             [uvw(0, 0), uvw(sy, 0), uvw(sy, sz), uvw(0, sz)])


def add_prism(b, pts, z0, z1, uv_scale=0.25, cap_top=True, cap_bottom=False):
    """Extrude a 2D polygon (list of (x,y)) between z0 and z1."""
    n = len(pts)
    base = len(b["verts"])
    for (x, y) in pts:
        b["verts"].append((x, y, z0))
    for (x, y) in pts:
        b["verts"].append((x, y, z1))
    # sides
    for i in range(n):
        j = (i + 1) % n
        x0, y0 = pts[i]
        x1, y1 = pts[j]
        seg = math.hypot(x1 - x0, y1 - y0)
        add_quad(b, (x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1),
                 [(0, 0), (seg * uv_scale, 0),
                  (seg * uv_scale, (z1 - z0) * uv_scale), (0, (z1 - z0) * uv_scale)])
    if cap_top:
        # fan triangulation for the cap (convex-ish footprints)
        idx = list(range(base + n, base + 2 * n))
        for i in range(1, n - 1):
            b["faces"].append((idx[0], idx[i], idx[i + 1]))
            b["uvs"].extend([(0, 0), (1, 0), (1, 1)])


def add_flat_poly(b, pts, z, uv_scale=0.25):
    """Flat polygon at height z (for road surfaces, markings)."""
    n = len(pts)
    base = len(b["verts"])
    for (x, y) in pts:
        b["verts"].append((x, y, z))
        b["uvs"].append((x * uv_scale, y * uv_scale))
    for i in range(1, n - 1):
        b["faces"].append((base, base + i, base + i + 1))


def ring_pts(cx, cy, r, n=10):
    return [(cx + r * math.cos(2 * math.pi * i / n),
             cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


# --------------------------------------------------------------------------
# load OSM data
# --------------------------------------------------------------------------
data = json.load(open(DATA, encoding="utf-8"))
cats = data["categories"]
buildings = cats["building"]
highways = cats["highway"]
water = cats["water"]
landuse = cats["landuse"]
other = cats["other"]


def poly_area(pts):
    a = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2


def poly_centroid(pts):
    x = sum(p[0] for p in pts) / len(pts)
    y = sum(p[1] for p in pts) / len(pts)
    return (x, y)


def dist_to_hero(pts):
    x, y = poly_centroid(pts)
    return math.hypot(x - HERO[0], y - HERO[1])


def edge_dir(pts):
    """Direction of the longest edge - used to orient facades along the street."""
    best = (1.0, 0.0)
    bl = -1
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        L = math.hypot(x2 - x1, y2 - y1)
        if L > bl:
            bl = L
            best = ((x2 - x1) / L, (y2 - y1) / L)
    return best


def building_height(b):
    t = b["tags"]
    if "height" in t:
        try:
            return float(t["height"])
        except ValueError:
            pass
    if "building:levels" in t:
        try:
            lv = float(t["building:levels"])
            return max(3.0, lv * 2.9)
        except ValueError:
            pass
    bt = t.get("building", "yes")
    return {
        "apartments": 24.0, "commercial": 12.0, "industrial": 8.0,
        "school": 12.0, "university": 15.0, "hospital": 18.0,
        "public": 10.0, "warehouse": 9.0, "construction": 6.0,
        "kindergarten": 7.0, "roof": 4.0,
    }.get(bt, 8.5)


# --------------------------------------------------------------------------
# HERO BUILDINGS
# --------------------------------------------------------------------------
def build_hero_building(b):
    """Detailed mixed-use / apartment building with real facade depth."""
    pts = b["coords"]
    t = b["tags"]
    bt = t.get("building", "yes")
    H = building_height(b)
    cx, cy = poly_centroid(pts)
    area = poly_area(pts)
    dx, dy = edge_dir(pts)
    # perpendicular (outward-ish)
    px, py = -dy, dx
    yaw = math.atan2(dy, dx)

    floors = max(1, int(round(H / 3.0)))
    is_apt = bt == "apartments"
    is_comm = bt in ("commercial", "yes", "retail")
    is_ind = bt in ("industrial", "warehouse", "manufacture")

    wall = MAT[f"APT_{RNG.randrange(4)}"] if is_apt else (
        MAT[f"CONC_{RNG.randrange(3)}"] if is_comm else MAT[f"BLOCK_{RNG.randrange(2)}"])
    if is_ind:
        wall = MAT[f"CONC_{RNG.randrange(3)}"]
    if not is_apt and RNG.random() < 0.18:
        wall = MAT["BRICK"]

    # --- main volume -----------------------------------------------------
    b_wall = bucket(wall)
    add_prism(b_wall, pts, 0.0, H, uv_scale=0.22)

    # --- ground floor shopfront (mixed-use Korean street) ---------------
    if is_comm or (is_apt and floors >= 4):
        # find the edge facing the hero centre for the shopfront
        n = len(pts)
        best_i, best_d = 0, 1e18
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            d = math.hypot(mx - HERO[0], my - HERO[1])
            L = math.hypot(x2 - x1, y2 - y1)
            if d < best_d and L > 4.0:
                best_d, best_i = d, i
        x1, y1 = pts[best_i]
        x2, y2 = pts[(best_i + 1) % n]
        L = math.hypot(x2 - x1, y2 - y1)
        if L > 4.0:
            ux, uy = (x2 - x1) / L, (y2 - y1) / L
            nx, ny = -uy, ux
            # make sure the normal points toward the hero centre
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            if (HERO[0] - mx) * nx + (HERO[1] - my) * ny < 0:
                nx, ny = -nx, -ny
            sf = bucket(SHOPFRONT_MATS[RNG.randrange(6)])
            # inset the shopfront slightly so it reads as glazing behind the wall
            inset = 0.12
            z0, z1 = 0.15, 3.4
            p0 = (x1 + nx * inset, y1 + ny * inset, z0)
            p1 = (x2 + nx * inset, y2 + ny * inset, z0)
            p2 = (x2 + nx * inset, y2 + ny * inset, z1)
            p3 = (x1 + nx * inset, y1 + ny * inset, z1)
            add_quad(sf, p0, p1, p2, p3,
                     [(0, 0), (L / 4.0, 0), (L / 4.0, 1), (0, 1)])

            # sign band above the shopfront
            sign = bucket(SIGN_MATS[RNG.randrange(12)])
            sz0, sz1 = 3.5, 4.5
            sp0 = (x1 + nx * (inset + 0.10), y1 + ny * (inset + 0.10), sz0)
            sp1 = (x2 + nx * (inset + 0.10), y2 + ny * (inset + 0.10), sz0)
            sp2 = (x2 + nx * (inset + 0.10), y2 + ny * (inset + 0.10), sz1)
            sp3 = (x1 + nx * (inset + 0.10), y1 + ny * (inset + 0.10), sz1)
            add_quad(sign, sp0, sp1, sp2, sp3, [(0, 0), (1, 0), (1, 1), (0, 1)])

            # vinyl awning over part of the shopfront
            if RNG.random() < 0.55:
                aw = bucket(AWNING_MATS[RNG.randrange(4)])
                aw_len = L * RNG.uniform(0.35, 0.65)
                ax0 = x1 + ux * RNG.uniform(0.1, 0.4) * L
                ay0 = y1 + uy * RNG.uniform(0.1, 0.4) * L
                depth = 1.1
                az = 3.05
                q0 = (ax0 + nx * 0.1, ay0 + ny * 0.1, az)
                q1 = (ax0 + ux * aw_len + nx * 0.1, ay0 + uy * aw_len + ny * 0.1, az)
                q2 = (ax0 + ux * aw_len + nx * depth, ay0 + uy * aw_len + ny * depth, az - 0.32)
                q3 = (ax0 + nx * depth, ay0 + ny * depth, az - 0.32)
                add_quad(aw, q0, q1, q2, q3, [(0, 0), (1, 0), (1, 1), (0, 1)])

    # --- apartment: balcony bands + roof ---------------------------------
    if is_apt:
        b_slab = bucket(MAT["CONC_DETAIL"])
        b_rail = bucket(MAT["FRAME"])
        # horizontal balcony slabs every 2 floors on the long faces
        for f in range(2, floors, 2):
            z = f * 3.0
            # project a slab slightly beyond the footprint
            out = 0.85
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                L = math.hypot(x2 - x1, y2 - y1)
                if L < 6.0:
                    continue
                ux, uy = (x2 - x1) / L, (y2 - y1) / L
                nx, ny = -uy, ux
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                # only on faces pointing away from centre (outer faces)
                if (mx - cx) * nx + (my - cy) * ny < 0:
                    continue
                # slab
                s0 = (x1 + nx * out, y1 + ny * out, z - 0.12)
                s1 = (x2 + nx * out, y2 + ny * out, z - 0.12)
                s2 = (x2 + nx * out, y2 + ny * out, z + 0.12)
                s3 = (x1 + nx * out, y1 + ny * out, z + 0.12)
                add_quad(b_slab, s0, s1, s2, s3,
                         [(0, 0), (L / 3, 0), (L / 3, 0.08), (0, 0.08)])
                # railing
                rz = z + 1.05
                r0 = (x1 + nx * out, y1 + ny * out, z + 0.12)
                r1 = (x2 + nx * out, y2 + ny * out, z + 0.12)
                r2 = (x2 + nx * out, y2 + ny * out, rz)
                r3 = (x1 + nx * out, y1 + ny * out, rz)
                add_quad(b_rail, r0, r1, r2, r3, [(0, 0), (L / 2, 0), (L / 2, 0.5), (0, 0.5)])

        # rooftop: stairwell box + water tank + antenna
        rw = min(6.0, math.sqrt(area) * 0.28)
        rh = 3.0
        add_box(b_slab, cx + RNG.uniform(-1, 1), cy + RNG.uniform(-1, 1), H + rh / 2,
                rw, rw * 0.8, rh, yaw, uv_scale=0.3)
        # water tank (cylinder-ish via low-poly ring)
        tank = bucket(MAT["RUST"])
        tx, ty = cx + RNG.uniform(-2, 2), cy + RNG.uniform(-2, 2)
        add_prism(tank, ring_pts(tx, ty, 1.1, 10), H + 0.2, H + 2.4, uv_scale=0.5)
        # antenna
        ant = bucket(MAT["METAL"])
        add_box(ant, cx + RNG.uniform(-3, 3), cy + RNG.uniform(-3, 3), H + 4.5,
                0.12, 0.12, 9.0, 0, uv_scale=0.5)

    # --- commercial / low-rise: parapet + roof units --------------------
    if is_comm and not is_apt:
        b_par = bucket(MAT["CONC_DETAIL"])
        # parapet: a thin ring on top of the walls
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            L = math.hypot(x2 - x1, y2 - y1)
            if L < 3:
                continue
            ux, uy = (x2 - x1) / L, (y2 - y1) / L
            nx, ny = -uy, ux
            q0 = (x1, y1, H)
            q1 = (x2, y2, H)
            q2 = (x2 + nx * 0.25, y2 + ny * 0.25, H + 0.9)
            q3 = (x1 + nx * 0.25, y1 + ny * 0.25, H + 0.9)
            add_quad(b_par, q0, q1, q2, q3, [(0, 0), (L / 2, 0), (L / 2, 0.3), (0, 0.3)])
        # rooftop AC units
        n_ac = RNG.randint(1, 3)
        for _ in range(n_ac):
            ax = cx + RNG.uniform(-3, 3)
            ay = cy + RNG.uniform(-3, 3)
            add_box(b_par, ax, ay, H + 0.55, 1.2, 0.9, 1.1,
                    RNG.uniform(0, 3.14), uv_scale=0.4)
        # water tank on some
        if RNG.random() < 0.5:
            add_prism(bucket(MAT["RUST"]), ring_pts(cx + RNG.uniform(-2, 2),
                                                     cy + RNG.uniform(-2, 2), 0.9, 8),
                      H + 0.1, H + 1.8, uv_scale=0.5)

    # --- industrial: big shallow roof, loading doors -------------------
    if is_ind:
        b_roof = bucket(MAT[f"ROOF_{RNG.randrange(3)}"])
        # gable-ish: a slightly raised ridge
        add_box(b_roof, cx, cy, H + 0.6, math.sqrt(area) * 0.9,
                math.sqrt(area) * 0.9, 1.2, yaw, uv_scale=0.15)
        # roller shutter door on one face
        n = len(pts)
        best_i, best_d = 0, 1e18
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            d = math.hypot(mx - HERO[0], my - HERO[1])
            L = math.hypot(x2 - x1, y2 - y1)
            if d < best_d and L > 5:
                best_d, best_i = d, i
        x1, y1 = pts[best_i]
        x2, y2 = pts[(best_i + 1) % n]
        L = math.hypot(x2 - x1, y2 - y1)
        if L > 5:
            ux, uy = (x2 - x1) / L, (y2 - y1) / L
            nx, ny = -uy, ux
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            if (HERO[0] - mx) * nx + (HERO[1] - my) * ny < 0:
                nx, ny = -nx, -ny
            sh = bucket(SHUTTER_MATS[RNG.randrange(3)])
            dw = min(5.0, L * 0.5)
            cxm = (x1 + x2) / 2
            cym = (y1 + y2) / 2
            p0 = (cxm - ux * dw / 2 + nx * 0.08, cym - uy * dw / 2 + ny * 0.08, 0.1)
            p1 = (cxm + ux * dw / 2 + nx * 0.08, cym + uy * dw / 2 + ny * 0.08, 0.1)
            p2 = (cxm + ux * dw / 2 + nx * 0.08, cym + uy * dw / 2 + ny * 0.08, 3.8)
            p3 = (cxm - ux * dw / 2 + nx * 0.08, cym - uy * dw / 2 + ny * 0.08, 3.8)
            add_quad(sh, p0, p1, p2, p3, [(0, 0), (1, 0), (1, 1), (0, 1)])

    # --- vertical projecting sign (very Korean) -------------------------
    if (is_comm or is_apt) and RNG.random() < 0.40:
        vs = bucket(VSIGN_MATS[RNG.randrange(6)])
        n = len(pts)
        # pick the face nearest the hero centre
        best_i, best_d = 0, 1e18
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            d = math.hypot(mx - HERO[0], my - HERO[1])
            if d < best_d:
                best_d, best_i = d, i
        x1, y1 = pts[best_i]
        x2, y2 = pts[(best_i + 1) % n]
        L = math.hypot(x2 - x1, y2 - y1)
        if L > 3:
            ux, uy = (x2 - x1) / L, (y2 - y1) / L
            nx, ny = -uy, ux
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            if (HERO[0] - mx) * nx + (HERO[1] - my) * ny < 0:
                nx, ny = -nx, -ny
            # projecting sign, perpendicular to the wall
            sz = RNG.uniform(4.0, max(4.5, H * 0.6))
            proj = 1.4
            sw = 0.9
            # two faces (front/back) so it reads from both directions
            for flip in (0, 1):
                ox = nx * (0.15 + proj * flip)
                oy = ny * (0.15 + proj * flip)
                p0 = (mx + ox, my + oy, sz)
                p1 = (mx + ox + ux * sw, my + oy + uy * sw, sz)
                p2 = (mx + ox + ux * sw, my + oy + uy * sw, sz + 2.4)
                p3 = (mx + ox, my + oy, sz + 2.4)
                add_quad(vs, p0, p1, p2, p3, [(0, 0), (1, 0), (1, 1), (0, 1)])


def build_simple_building(b, detail=True):
    """Mid/far ring: real footprint, correct height, light facade detail."""
    pts = b["coords"]
    t = b["tags"]
    bt = t.get("building", "yes")
    H = building_height(b)
    area = poly_area(pts)
    cx, cy = poly_centroid(pts)

    is_apt = bt == "apartments"
    if is_apt:
        wall = MAT[f"APT_{RNG.randrange(4)}"]
        uv = 0.30
    elif bt == "industrial":
        wall = MAT[f"CONC_{RNG.randrange(3)}"]
        uv = 0.18
    else:
        wall = MAT[f"CONC_{RNG.randrange(3)}"] if RNG.random() < 0.6 else MAT[f"BLOCK_{RNG.randrange(2)}"]
        uv = 0.22

    add_prism(bucket(wall), pts, 0.0, H, uv_scale=uv)

    if detail:
        # parapet + a couple of roof units keep silhouettes from reading as plain boxes
        b_par = bucket(MAT["CONC_DETAIL"])
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            L = math.hypot(x2 - x1, y2 - y1)
            if L < 4:
                continue
            ux, uy = (x2 - x1) / L, (y2 - y1) / L
            nx, ny = -uy, ux
            add_quad(b_par, (x1, y1, H), (x2, y2, H),
                     (x2 + nx * 0.2, y2 + ny * 0.2, H + 0.6),
                     (x1 + nx * 0.2, y1 + ny * 0.2, H + 0.6),
                     [(0, 0), (L / 3, 0), (L / 3, 0.2), (0, 0.2)])
        if is_apt:
            add_box(b_par, cx, cy, H + 1.4, 5.0, 4.0, 2.8, 0, uv_scale=0.3)
            add_prism(bucket(MAT["RUST"]), ring_pts(cx + 2, cy + 2, 0.9, 8),
                      H + 0.1, H + 1.7, uv_scale=0.5)
        elif RNG.random() < 0.4:
            add_box(b_par, cx + RNG.uniform(-2, 2), cy + RNG.uniform(-2, 2),
                    H + 0.5, 1.1, 0.8, 1.0, RNG.uniform(0, 3.14), uv_scale=0.4)


# --------------------------------------------------------------------------
# ROADS
# --------------------------------------------------------------------------
def road_width(t):
    hw = t.get("highway")
    lanes = t.get("lanes")
    if lanes and lanes.isdigit():
        return max(3.0, int(lanes) * 3.2)
    return {
        "primary": 14.0, "primary_link": 8.0, "secondary": 11.0,
        "secondary_link": 7.0, "tertiary": 9.0, "tertiary_link": 6.5,
        "residential": 7.0, "unclassified": 6.0, "living_street": 5.0,
        "service": 4.5, "footway": 1.8, "path": 1.2, "cycleway": 2.0,
        "pedestrian": 3.0, "steps": 1.5, "track": 2.5,
    }.get(hw, 5.0)


def offset_polyline(pts, width):
    """Return left and right offset polylines for a road of given width."""
    n = len(pts)
    left, right = [], []
    for i in range(n):
        if i == 0:
            dx, dy = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
        elif i == n - 1:
            dx, dy = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
        else:
            dx = pts[i + 1][0] - pts[i - 1][0]
            dy = pts[i + 1][1] - pts[i - 1][1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        left.append((pts[i][0] + nx * width / 2, pts[i][1] + ny * width / 2))
        right.append((pts[i][0] - nx * width / 2, pts[i][1] - ny * width / 2))
    return left, right


def build_road(f, width, z=0.02, mat_name="ASPHALT", uv=0.25):
    pts = f["coords"]
    if len(pts) < 2:
        return
    left, right = offset_polyline(pts, width)
    b = bucket(MAT[mat_name])
    for i in range(len(pts) - 1):
        add_quad(b, (left[i][0], left[i][1], z), (left[i + 1][0], left[i + 1][1], z),
                 (right[i + 1][0], right[i + 1][1], z), (right[i][0], right[i][1], z),
                 [(0, 0), (1, 0), (1, 1), (0, 1)])


def build_road_detail(f, width):
    """Kerbs, sidewalks, centre line for hero-ring roads."""
    pts = f["coords"]
    if len(pts) < 2:
        return
    hw = f["tags"].get("highway")
    major = hw in ("primary", "secondary", "tertiary", "primary_link", "secondary_link",
                   "tertiary_link")
    if not major:
        return
    # sidewalks
    sw = 2.2
    left, right = offset_polyline(pts, width + sw * 2)
    lw, _ = offset_polyline(pts, width)
    b_pave = bucket(MAT["PAVE"])
    for i in range(len(pts) - 1):
        # left sidewalk
        add_quad(b_pave, (left[i][0], left[i][1], 0.14), (left[i + 1][0], left[i + 1][1], 0.14),
                 (lw[i + 1][0], lw[i + 1][1], 0.14), (lw[i][0], lw[i][1], 0.14),
                 [(0, 0), (1, 0), (1, 1), (0, 1)])
        add_quad(b_pave, (lw[i][0], lw[i][1], 0.14), (lw[i + 1][0], lw[i + 1][1], 0.14),
                 (right[i + 1][0], right[i + 1][1], 0.14), (right[i][0], right[i][1], 0.14),
                 [(0, 0), (1, 0), (1, 1), (0, 1)])
    # kerb
    b_kerb = bucket(MAT["CONC_DETAIL"])
    for i in range(len(pts) - 1):
        for side in (left, right):
            x1, y1 = side[i]
            x2, y2 = side[i + 1]
            add_quad(b_kerb, (x1, y1, 0.0), (x2, y2, 0.0), (x2, y2, 0.16), (x1, y1, 0.16),
                     [(0, 0), (1, 0), (1, 0.2), (0, 0.2)])

    # centre line
    b_line = bucket(MAT["ROAD_YELLOW"])
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        L = math.hypot(x2 - x1, y2 - y1)
        if L < 3:
            continue
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        nx, ny = -uy, ux
        # dashes
        t = 0.0
        while t < L:
            seg = min(2.5, L - t)
            if int(t / 2.5) % 2 == 0:
                a0 = (x1 + ux * t + nx * 0.08, y1 + uy * t + ny * 0.08, 0.03)
                a1 = (x1 + ux * (t + seg) + nx * 0.08, y1 + uy * (t + seg) + ny * 0.08, 0.03)
                a2 = (x1 + ux * (t + seg) - nx * 0.08, y1 + uy * (t + seg) - ny * 0.08, 0.03)
                a3 = (x1 + ux * t - nx * 0.08, y1 + uy * t - ny * 0.08, 0.03)
                add_quad(b_line, a0, a1, a2, a3, [(0, 0), (1, 0), (1, 1), (0, 1)])
            t += 2.5


# --------------------------------------------------------------------------
# STREET FURNITURE
# --------------------------------------------------------------------------
def build_street_furniture(roads):
    """Lamps, poles, bins, planters along hero-ring roads."""
    b_lamp = bucket(MAT["METAL"])
    b_white = bucket(MAT["WHITE_PAINT"])
    b_bin = bucket(MAT["GREEN_BIN"])
    b_planter = bucket(MAT["CONC_DETAIL"])
    b_shrub = bucket(MAT["LEAF"])

    placed = 0
    for f in roads:
        pts = f["coords"]
        hw = f["tags"].get("highway")
        if hw not in ("primary", "secondary", "tertiary", "residential"):
            continue
        width = road_width(f["tags"])
        left, right = offset_polyline(pts, width + 4.0)
        # walk along the polyline, place furniture every ~22 m
        for side_poly in (left, right):
            acc = 0.0
            for i in range(len(side_poly) - 1):
                x1, y1 = side_poly[i]
                x2, y2 = side_poly[i + 1]
                L = math.hypot(x2 - x1, y2 - y1)
                if L < 1:
                    continue
                ux, uy = (x2 - x1) / L, (y2 - y1) / L
                t = 0.0
                while t < L:
                    if acc % 22.0 < 1.0:
                        px, py = x1 + ux * t, y1 + uy * t
                        if math.hypot(px - HERO[0], py - HERO[1]) <= RADIUS:
                            # lamp post
                            add_box(b_lamp, px, py, 2.6, 0.14, 0.14, 5.2, 0, uv_scale=0.5)
                            add_box(b_white, px + ux * 0.5, py + uy * 0.5, 5.15,
                                    0.9, 0.22, 0.16, math.atan2(uy, ux), uv_scale=0.5)
                            if RNG.random() < 0.35:
                                add_box(b_bin, px + 1.2, py + 1.2, 0.45,
                                        0.5, 0.5, 0.9, RNG.uniform(0, 3), uv_scale=0.5)
                            if RNG.random() < 0.3:
                                add_box(b_planter, px - 1.3, py - 1.3, 0.3,
                                        1.1, 0.5, 0.6, 0, uv_scale=0.4)
                                add_box(b_shrub, px - 1.3, py - 1.3, 0.85,
                                        1.0, 0.45, 0.5, 0, uv_scale=0.4)
                            placed += 1
                    acc += 1.0
                    t += 1.0
    print(f"  street furniture placed: {placed}")


def build_trees(roads):
    """Street trees along hero-ring roads - trunk + canopy, not a prism."""
    b_trunk = bucket(MAT["TRUNK"])
    b_leaf = bucket(MAT["LEAF"])
    b_leaf2 = bucket(MAT["LEAF2"])

    count = 0
    for f in roads:
        pts = f["coords"]
        hw = f["tags"].get("highway")
        if hw not in ("primary", "secondary", "tertiary", "residential"):
            continue
        width = road_width(f["tags"])
        left, right = offset_polyline(pts, width + 6.5)
        for side_poly in (left, right):
            for i in range(len(side_poly) - 1):
                x1, y1 = side_poly[i]
                x2, y2 = side_poly[i + 1]
                L = math.hypot(x2 - x1, y2 - y1)
                if L < 1:
                    continue
                ux, uy = (x2 - x1) / L, (y2 - y1) / L
                t = RNG.uniform(0, 12)
                while t < L:
                    px, py = x1 + ux * t, y1 + uy * t
                    if math.hypot(px - HERO[0], py - HERO[1]) <= RADIUS:
                        # trunk: 3 stacked segments with slight lean
                        h = RNG.uniform(3.4, 5.2)
                        lean_x = RNG.uniform(-0.25, 0.25)
                        lean_y = RNG.uniform(-0.25, 0.25)
                        segs = 3
                        for s in range(segs):
                            z = h * s / segs
                            r = 0.16 * (1 - s * 0.22)
                            fx = lean_x * s / segs
                            fy = lean_y * s / segs
                            add_prism(b_trunk, ring_pts(px + fx, py + fy, r, 6),
                                      z, z + h / segs, uv_scale=0.8,
                                      cap_top=False, cap_bottom=False)
                        # canopy: 3 overlapping spheres of low-poly rings
                        cxp = px + lean_x
                        cyp = py + lean_y
                        leaf_b = b_leaf if RNG.random() < 0.6 else b_leaf2
                        for k in range(3):
                            ox = RNG.uniform(-1.1, 1.1)
                            oy = RNG.uniform(-1.1, 1.1)
                            oz = h + RNG.uniform(-0.3, 0.9)
                            rr = RNG.uniform(1.3, 2.0)
                            add_prism(leaf_b, ring_pts(cxp + ox, cyp + oy, rr, 7),
                                      oz - rr * 0.7, oz + rr * 0.7,
                                      uv_scale=0.35, cap_top=True, cap_bottom=True)
                        count += 1
                    t += RNG.uniform(9, 16)
    print(f"  trees planted: {count}")


# --------------------------------------------------------------------------
# GROUND + WATER
# --------------------------------------------------------------------------
def build_ground():
    """Ground with landuse patches. The base is a muted asphalt-grey so it never
    reads as a bright slab; real landuse polygons sit on top of it."""
    # base ground: neutral dark grey, barely visible under the city
    b = bucket(MAT["DIRT"])
    add_quad(b, (-7000, -5200, -0.05), (3000, -5200, -0.05),
             (3000, 5200, -0.05), (-7000, 5200, -0.05),
             [(0, 0), (60, 0), (60, 48), (0, 48)])

    # landuse patches
    for f in landuse:
        pts = f["coords"]
        if len(pts) < 3:
            continue
        lu = f["tags"].get("landuse", "")
        if lu == "industrial":
            add_flat_poly(bucket(MAT["DIRT"]), pts, 0.01, uv_scale=0.2)
        elif lu in ("grass", "forest", "meadow"):
            add_flat_poly(bucket(MAT["GRASS"]), pts, 0.012, uv_scale=0.25)

    # water
    b_w = bucket(MAT["WATER"])
    for f in water:
        pts = f["coords"]
        if len(pts) >= 3:
            add_flat_poly(b_w, pts, 0.005, uv_scale=0.1)


# --------------------------------------------------------------------------
# BUILD
# --------------------------------------------------------------------------
print("\n[1/5] ground")
build_ground()

print("[2/5] roads")
hero_roads = []
mid_roads = []
for f in highways:
    pts = f["coords"]
    if len(pts) < 2:
        continue
    d = dist_to_hero(pts)
    w = road_width(f["tags"])
    if d <= RADIUS:
        build_road(f, w)
        build_road_detail(f, w)
        hero_roads.append(f)
    elif d <= RADIUS * 3.5:
        build_road(f, w)
        mid_roads.append(f)
print(f"  hero roads: {len(hero_roads)}, mid roads: {len(mid_roads)}")

print("[3/5] buildings")
n_hero = n_mid = n_far = 0
for b in buildings:
    pts = b["coords"]
    if len(pts) < 3:
        continue
    d = dist_to_hero(pts)
    if d <= RADIUS:
        build_hero_building(b)
        n_hero += 1
    elif d <= RADIUS * 3.5:
        build_simple_building(b, detail=True)
        n_mid += 1
    else:
        build_simple_building(b, detail=False)
        n_far += 1
print(f"  hero: {n_hero}, mid: {n_mid}, far: {n_far}")

print("[4/5] street furniture")
build_street_furniture(hero_roads)

print("[5/5] trees")
build_trees(hero_roads)

# --------------------------------------------------------------------------
# realise meshes
# --------------------------------------------------------------------------
print("\nrealising meshes...")
total_tris = 0
for name, bk in BUCKETS.items():
    if not bk["verts"]:
        continue
    me = bpy.data.meshes.new(name)
    me.from_pydata(bk["verts"], [], bk["faces"])
    me.validate(verbose=False)
    uv_layer = me.uv_layers.new(name="UVMap")
    # from_pydata doesn't take uvs, so assign per-loop from our per-face uv list
    uvs = bk["uvs"]
    li = 0
    for poly in me.polygons:
        for _ in poly.loop_indices:
            if li < len(uvs):
                uv_layer.data[li].uv = uvs[li]
            li += 1
    me.materials.append(bk["mat"])
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    total_tris += sum(len(p.vertices) - 2 for p in me.polygons)
    print(f"  {name:24s} verts={len(bk['verts']):7d} tris={sum(len(p.vertices)-2 for p in me.polygons):8d}")

print(f"\nTOTAL triangles: {total_tris:,}")

# --------------------------------------------------------------------------
# save + export
# --------------------------------------------------------------------------
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print(f"saved blend: {OUT_BLEND}")

# glTF export
bpy.ops.export_scene.gltf(
    filepath=OUT_GLB,
    export_format="GLB",
    export_apply=True,
    export_yup=True,
    export_texcoords=True,
    export_normals=True,
    export_materials="EXPORT",
    export_image_format="AUTO",
    use_selection=False,
)
print(f"saved glb:  {OUT_GLB}")
print(f"  size: {os.path.getsize(OUT_GLB)/1e6:.1f} MB")

# --------------------------------------------------------------------------
# review renders
# --------------------------------------------------------------------------
if DO_RENDER:
    print("\nrendering review views...")
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    sc.render.film_transparent = False
    # sky
    world = bpy.data.worlds.new("W")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.42, 0.58, 0.82, 1)
    bg.inputs["Strength"].default_value = 1.6
    # sun
    sun_data = bpy.data.lights.new("Sun", type="SUN")
    sun_data.energy = 4.0
    sun_data.angle = math.radians(1.5)
    sun = bpy.data.objects.new("Sun", sun_data)
    sun.rotation_euler = (math.radians(52), 0, math.radians(35))
    sc.collection.objects.link(sun)

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.clip_end = 20000
    cam = bpy.data.objects.new("Cam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def look_at(obj, target):
        d = Vector(target) - obj.location
        rot = d.to_track_quat("-Z", "Y").to_euler()
        obj.rotation_euler = rot

    views = [
        ("hero_street", (HERO[0], HERO[1] + 40, 1.7), (HERO[0], HERO[1] - 40, 12)),
        ("hero_oblique", (HERO[0] - 260, HERO[1] + 300, 90), (HERO[0], HERO[1], 10)),
        ("hero_aerial", (HERO[0] - 420, HERO[1] + 520, 380), (HERO[0], HERO[1], 0)),
    ]
    for name, pos, tgt in views:
        cam.location = pos
        look_at(cam, tgt)
        sc.render.filepath = os.path.join(PREV, name + ".png")
        bpy.ops.render.render(write_still=True)
        print(f"  {name}")

print("\nDONE")
