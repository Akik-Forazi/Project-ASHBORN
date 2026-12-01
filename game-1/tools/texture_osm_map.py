"""Add textures, UVs, road markings, roof detail and vegetation to the OSM map.

Run via Blender MCP execute_blender_code:
    exec(compile(open('/home/akik/programing/project-ahborn/game-1/tools/texture_osm_map.py').read(), 'texture_osm_map.py', 'exec'), globals())
"""
import bpy
import json
import math
import os
import random
from mathutils import Vector

ROOT = '/home/akik/programing/project-ahborn/game-1'
TEX = os.path.join(ROOT, 'assets', 'textures')
DATA = os.path.join(ROOT, 'data', 'osm', 'oido_all_layers.json')
BLEND = os.path.join(ROOT, 'assets', 'blender', 'oido_textured_map.blend')
GLB = os.path.join(ROOT, 'assets', 'models', 'oido_textured_map.glb')
PREV = os.path.join(ROOT, 'assets', 'previews', 'oido_textured_map_views')
os.makedirs(PREV, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'assets', 'blender', 'oido_real_map.blend'))
sc = bpy.context.scene
sc.name = 'OIDO_TEXTURED_MAP'

with open(DATA, encoding='utf-8') as fh:
    doc = json.load(fh)
cats = doc['categories']

def load_tex(name):
    return bpy.data.images.load(os.path.join(TEX, name), check_existing=True)

IMAGES = {k: load_tex(k + '.png') for k in
          ('asphalt', 'concrete', 'grass', 'roof', 'sand', 'water', 'facade')}

def bind(material_name, image):
    m = bpy.data.materials.get(material_name)
    if not m or not image:
        return
    nodes = m.node_tree.nodes
    bsdf = nodes.get('Principled BSDF')
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = image
    tex.interpolation = 'Linear'
    m.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])

bind('M_Real_Water', IMAGES['water'])
bind('M_Land_Industrial', IMAGES['concrete'])
bind('M_Land_Residential', IMAGES['sand'])
bind('M_Land_Green', IMAGES['grass'])
bind('M_Road_Major', IMAGES['asphalt'])
bind('M_Road_Minor', IMAGES['asphalt'])
bind('M_Path', IMAGES['sand'])
bind('M_Real_Building', IMAGES['facade'])
bind('M_Real_Other', IMAGES['concrete'])
# roofs use a separate material so they don't get windows
M_ROOF = bpy.data.materials.new('M_Roof_Texture')
M_ROOF.use_nodes = True
bind('M_Roof_Texture', IMAGES['roof'])

# ---------- UVs: planar for flat surfaces, side-projected for walls ----------
def generate_uvs(obj, scale=8.0):
    mesh = obj.data
    uv = mesh.uv_layers.get('UVMap') or mesh.uv_layers.new(name='UVMap')
    mw = obj.matrix_world
    for poly in mesh.polygons:
        nx, ny, nz = poly.normal
        for li in poly.loop_indices:
            v = mw @ mesh.vertices[mesh.loops[li].vertex_index].co
            if abs(nz) > 0.7:
                u, vv = v.x / scale, v.y / scale
            elif abs(nx) > abs(ny):
                u, vv = v.y / scale, v.z / (scale * 0.6)
            else:
                u, vv = v.x / scale, v.z / (scale * 0.6)
            uv.data[li].uv = (u, vv)

for o in sc.objects:
    if o.type == 'MESH':
        generate_uvs(o, 8.0 if 'BUILDING' not in o.name else 6.0)

# Roof faces get the roof texture instead of the facade texture
for o in sc.objects:
    if o.type == 'MESH' and o.name.startswith('BUILDINGS_'):
        o.data.materials.append(M_ROOF)
        roof_index = len(o.data.materials) - 1
        for poly in o.data.polygons:
            if abs(poly.normal.z) > 0.7:
                poly.material_index = roof_index

# ---------- ground plane so there is no empty grey void ----------
ground_mesh = bpy.data.meshes.new('GROUND_BASE')
verts = [(-1250, -1400, -0.06), (650, -1400, -0.06), (650, 1600, -0.06), (-1250, 1600, -0.06)]
ground_mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
ground_mesh.update()
guv = ground_mesh.uv_layers.new(name='UVMap')
for i, uvcoord in enumerate(((0, 0), (240, 0), (240, 360), (0, 360))):
    guv.data[i].uv = uvcoord
M_GROUND = bpy.data.materials.new('M_Ground_Grass')
M_GROUND.use_nodes = True
bind('M_Ground_Grass', IMAGES['grass'])
ground_mesh.materials.append(M_GROUND)
ground = bpy.data.objects.new('GROUND_BASE', ground_mesh)
sc.collection.objects.link(ground)

# ---------- road markings ----------
M_MARK = bpy.data.materials.new('M_Road_Markings')
M_MARK.use_nodes = True
mb = M_MARK.node_tree.nodes.get('Principled BSDF')
mb.inputs['Base Color'].default_value = (0.85, 0.84, 0.78, 1)
mb.inputs['Roughness'].default_value = 0.8
mark_verts, mark_faces = [], []
for w in cats['highway']:
    if w['tags'].get('highway') not in ('motorway', 'trunk', 'primary', 'secondary', 'tertiary'):
        continue
    cs = w['coords']
    dist = 0.0
    for i in range(len(cs) - 1):
        x1, y1 = cs[i]
        x2, y2 = cs[i + 1]
        length = math.hypot(x2 - x1, y2 - y1)
        if length < 0.1:
            continue
        dx, dy = (x2 - x1) / length, (y2 - y1) / length
        nx, ny = -dy, dx
        t = 0.0
        while t < length:
            a = max(t, 0.0)
            b = min(t + 5.0, length)
            if (int(dist + a) // 12) % 2 == 0 and b - a > 1.0:
                p1 = (x1 + dx * a, y1 + dy * a)
                p2 = (x1 + dx * b, y1 + dy * b)
                wd = 0.14
                base = len(mark_verts)
                mark_verts.extend([
                    (p1[0] + nx * wd, p1[1] + ny * wd, 0.055),
                    (p1[0] - nx * wd, p1[1] - ny * wd, 0.055),
                    (p2[0] - nx * wd, p2[1] - ny * wd, 0.055),
                    (p2[0] + nx * wd, p2[1] + ny * wd, 0.055)])
                mark_faces.append((base, base + 1, base + 2, base + 3))
            t += 12.0
        dist += length
if mark_verts:
    mm = bpy.data.meshes.new('ROAD_MARKINGS')
    mm.from_pydata(mark_verts, [], mark_faces)
    mm.update()
    mm.materials.append(M_MARK)
    o = bpy.data.objects.new('ROAD_MARKINGS', mm)
    sc.collection.objects.link(o)
    generate_uvs(o, 4.0)

# ---------- roof parapets ----------
para_verts, para_faces = [], []
M_PARA = bpy.data.materials.new('M_Parapet')
M_PARA.use_nodes = True
bind('M_Parapet', IMAGES['roof'])
for w in cats['building']:
    r = []
    for x, y in w['coords']:
        if not r or abs(x - r[-1][0]) > 0.01 or abs(y - r[-1][1]) > 0.01:
            r.append((x, y))
    if len(r) < 3:
        continue
    h = 7.0
    try:
        if 'height' in w['tags']:
            h = min(max(float(w['tags']['height']), 2.5), 60.0)
        elif 'building:levels' in w['tags']:
            h = min(max(float(w['tags']['building:levels']) * 3.0, 2.5), 60.0)
    except (ValueError, TypeError):
        pass
    for i in range(len(r)):
        x1, y1 = r[i]
        x2, y2 = r[(i + 1) % len(r)]
        if math.hypot(x2 - x1, y2 - y1) < 1.0:
            continue
        dx, dy = x2 - x1, y2 - y1
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln * 0.25, dx / ln * 0.25
        base = len(para_verts)
        para_verts.extend([(x1 + nx, y1 + ny, h), (x1 - nx, y1 - ny, h),
                           (x2 - nx, y2 - ny, h), (x2 + nx, y2 + ny, h),
                           (x1 + nx, y1 + ny, h + 0.5), (x1 - nx, y1 - ny, h + 0.5),
                           (x2 - nx, y2 - ny, h + 0.5), (x2 + nx, y2 + ny, h + 0.5)])
        para_faces.extend([(base, base + 1, base + 5, base + 4),
                           (base + 1, base + 2, base + 6, base + 5),
                           (base + 2, base + 3, base + 7, base + 6),
                           (base + 3, base, base + 4, base + 7),
                           (base + 4, base + 5, base + 6, base + 7)])
if para_verts:
    pm = bpy.data.meshes.new('ROOF_PARAPETS')
    pm.from_pydata(para_verts, [], para_faces)
    pm.update()
    pm.materials.append(M_PARA)
    o = bpy.data.objects.new('ROOF_PARAPETS', pm)
    sc.collection.objects.link(o)
    generate_uvs(o, 4.0)

# ---------- vegetation on green landuse ----------
def inside(pt, poly):
    x, y = pt
    c = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c

rng = random.Random(42)
tverts, tfaces = [], []
count = 0
for w in cats['landuse']:
    if w['tags'].get('landuse') not in ('grass', 'forest', 'farmyard') or count >= 300:
        continue
    r = []
    for x, y in w['coords']:
        if not r or abs(x - r[-1][0]) > 0.01 or abs(y - r[-1][1]) > 0.01:
            r.append((x, y))
    if len(r) < 3:
        continue
    minx, maxx = min(p[0] for p in r), max(p[0] for p in r)
    miny, maxy = min(p[1] for p in r), max(p[1] for p in r)
    area = max((maxx - minx) * (maxy - miny), 1.0)
    tries = min(int(area / 900) + 3, 40)
    for _ in range(tries):
        if count >= 300:
            break
        x = rng.uniform(minx, maxx)
        y = rng.uniform(miny, maxy)
        if not inside((x, y), r):
            continue
        count += 1
        base = len(tverts)
        # trunk (6-sided prism)
        for k in range(6):
            a = k * math.tau / 6
            tverts.append((x + 0.18 * math.cos(a), y + 0.18 * math.sin(a), 0.1))
        for k in range(6):
            a = k * math.tau / 6
            tverts.append((x + 0.18 * math.cos(a), y + 0.18 * math.sin(a), 2.2))
        for k in range(6):
            tfaces.append((base + k, base + (k + 1) % 6, base + 6 + (k + 1) % 6, base + 6 + k))
        # canopy (6-sided cone)
        cone_base = len(tverts)
        for k in range(6):
            a = k * math.tau / 6
            tverts.append((x + 1.4 * math.cos(a), y + 1.4 * math.sin(a), 1.8))
        tverts.append((x, y, 5.5))
        for k in range(6):
            tfaces.append((cone_base + k, cone_base + (k + 1) % 6, cone_base + 6))
M_TREE = bpy.data.materials.new('M_Tree')
M_TREE.use_nodes = True
tb = M_TREE.node_tree.nodes.get('Principled BSDF')
tb.inputs['Base Color'].default_value = (0.18, 0.31, 0.16, 1)
if tverts:
    tm = bpy.data.meshes.new('TREES')
    tm.from_pydata(tverts, [], tfaces)
    tm.update()
    tm.materials.append(M_TREE)
    o = bpy.data.objects.new('TREES', tm)
    sc.collection.objects.link(o)

# ---------- lighting / render ----------
sun = bpy.data.objects.get('SUN')
if sun:
    sun.data.energy = 2.6
    sun.data.color = (1.0, 0.96, 0.88)
bg = sc.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (0.30, 0.36, 0.44, 1)
bg.inputs['Strength'].default_value = 1.0
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 12
sc.render.resolution_x = 1000
sc.render.resolution_y = 650
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Standard'

def render_view(name, loc, target, lens):
    cd = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cd.clip_end = 50000.0
    cd.lens = lens
    sc.camera = cam
    fp = os.path.join(PREV, name + '.png')
    sc.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.cameras.remove(cd)
    return os.path.getsize(fp)

views = {
    'top': render_view('01_top', (-3000, 0, 6000), (-3000, 0, 0), 22),
    'sea_oblique': render_view('02_sea_oblique', (-3900, -3200, 900), (-3500, -300, 0), 28),
    'road_eye': render_view('03_road_eye', (-2500, -600, 1.7), (-1900, 200, 2.0), 25),
}

bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=False, export_yup=True)

result = {
    'blend': BLEND,
    'glb': GLB,
    'glb_bytes': os.path.getsize(GLB),
    'textures': sorted(os.listdir(TEX)),
    'road_marking_faces': len(mark_faces),
    'parapet_faces': len(para_faces),
    'trees': count,
    'views': views,
}
