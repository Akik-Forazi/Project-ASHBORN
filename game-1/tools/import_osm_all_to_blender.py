"""Build a real-map Blender/Godot asset from the extracted OSM layers.

Run via Blender MCP execute_blender_code:
    exec(compile(open('/home/akik/programing/project-ahborn/game-1/tools/import_osm_all_to_blender.py').read(), 'import_osm_all_to_blender.py', 'exec'), globals())

Creates a fresh scene, generates roads / water / landuse / buildings / railway
geometry, saves oido_real_map.blend + GLB, and renders three inspection views.
"""
import bpy
import json
import math
import os
from mathutils import Vector

SRC = '/home/akik/programing/project-ahborn/game-1/data/osm/oido_all_layers.json'
ROOT = '/home/akik/programing/project-ahborn/game-1'
BLEND = os.path.join(ROOT, 'assets', 'blender', 'oido_real_map.blend')
GLB = os.path.join(ROOT, 'assets', 'models', 'oido_real_map.glb')
PREV = os.path.join(ROOT, 'assets', 'previews', 'oido_real_map_views')
os.makedirs(PREV, exist_ok=True)

with open(SRC, encoding='utf-8') as fh:
    doc = json.load(fh)
cats = doc['categories']

bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
sc = bpy.context.scene
sc.name = 'OIDO_REAL_MAP'
sc.unit_settings.system = 'METRIC'
sc.unit_settings.length_unit = 'METERS'

def collection(name):
    c = bpy.data.collections.new(name)
    sc.collection.children.link(c)
    return c

COL = {
    'water': collection('01_WATER'),
    'landuse': collection('02_LANDUSE'),
    'roads_major': collection('03_ROADS_MAJOR'),
    'roads_minor': collection('04_ROADS_MINOR'),
    'paths': collection('05_PATHS'),
    'railway': collection('06_RAILWAY'),
    'buildings': collection('07_BUILDINGS'),
    'other': collection('08_OTHER'),
}

def material(name, rgba, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = rgba
    b.inputs['Roughness'].default_value = rough
    return m

MATS = {
    'water': material('M_Real_Water', (0.10, 0.20, 0.27, 1), 0.3),
    'land_industrial': material('M_Land_Industrial', (0.34, 0.35, 0.36, 1)),
    'land_residential': material('M_Land_Residential', (0.42, 0.39, 0.35, 1)),
    'land_green': material('M_Land_Green', (0.24, 0.33, 0.22, 1)),
    'road_major': material('M_Road_Major', (0.13, 0.14, 0.16, 1)),
    'road_minor': material('M_Road_Minor', (0.20, 0.21, 0.23, 1)),
    'path': material('M_Path', (0.38, 0.35, 0.30, 1)),
    'rail': material('M_Rail', (0.16, 0.16, 0.18, 1)),
    'building': material('M_Real_Building', (0.58, 0.59, 0.61, 1)),
    'other': material('M_Real_Other', (0.30, 0.31, 0.33, 1)),
}

def ring(coords):
    out = []
    for x, y in coords:
        if out and abs(x - out[-1][0]) < 0.01 and abs(y - out[-1][1]) < 0.01:
            continue
        out.append((x, y))
    return out

def poly_mesh(coords, z):
    r = ring(coords)
    if len(r) < 3:
        return [], []
    return [(x, y, z) for x, y in r], [tuple(range(len(r)))]

def ribbon_mesh(coords, width, z=0.02):
    if len(coords) < 2:
        return [], []
    left, right = [], []
    for i, (x, y) in enumerate(coords):
        p = coords[i - 1] if i > 0 else coords[i]
        n = coords[i + 1] if i < len(coords) - 1 else coords[i]
        dx, dy = n[0] - p[0], n[1] - p[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        left.append((x + nx * width * 0.5, y + ny * width * 0.5, z))
        right.append((x - nx * width * 0.5, y - ny * width * 0.5, z))
    verts = left + right
    faces = [(i, i + 1, len(left) + i + 1, len(left) + i) for i in range(len(left) - 1)]
    return verts, faces

def mesh_object(name, verts, faces, mat, target):
    if not verts:
        return None
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.update()
    m.materials.append(mat)
    o = bpy.data.objects.new(name, m)
    target.objects.link(o)
    return o

def collate(items, builder, mat, target, name):
    verts, faces = [], []
    for item in items:
        v, f = builder(item)
        if v:
            off = len(verts)
            verts.extend(v)
            faces.extend(tuple(off + i for i in face) for face in f)
    return mesh_object(name, verts, faces, mat, target)

def height_of(tags):
    try:
        if 'height' in tags:
            return min(max(float(tags['height']), 2.5), 60.0)
        if 'building:levels' in tags:
            return min(max(float(tags['building:levels']) * 3.0, 2.5), 60.0)
    except (ValueError, TypeError):
        pass
    return 7.0

made = {}

# Water polygons
def water_builder(w):
    t = w['tags']
    if w['coords'][0] == w['coords'][-1] and t.get('natural') == 'water':
        return poly_mesh(w['coords'], 0.04)
    if t.get('waterway') in ('river', 'stream', 'canal', 'riverbank'):
        width = 12.0 if t.get('waterway') == 'river' else 5.0
        return ribbon_mesh(w['coords'], width, 0.04)
    return [], []

made['water'] = collate(cats['water'], water_builder, MATS['water'], COL['water'], 'WATER_SURFACES')

# Landuse polygons
for label, keys, matkey in (
    ('industrial', {'industrial', 'port', 'warehouse'}, 'land_industrial'),
    ('residential', {'residential', 'commercial', 'retail'}, 'land_residential'),
    ('green', {'grass', 'forest', 'farmyard'}, 'land_green'),
):
    selected = [w for w in cats['landuse'] if w['tags'].get('landuse') in keys]
    made['landuse_' + label] = collate(
        selected, lambda w: poly_mesh(w['coords'], 0.01), MATS[matkey], COL['landuse'], 'LANDUSE_' + label.upper())

# Roads
MAJOR = {'motorway', 'trunk', 'primary', 'secondary', 'tertiary'}
MINOR = {'residential', 'unclassified', 'living_street', 'service'}
PATHS = {'footway', 'path', 'pedestrian', 'cycleway', 'steps'}
WIDTH = {'motorway': 26, 'trunk': 22, 'primary': 18, 'secondary': 14, 'tertiary': 11,
         'residential': 8, 'unclassified': 7, 'living_street': 7, 'service': 6,
         'footway': 2.5, 'path': 2.5, 'pedestrian': 4, 'cycleway': 3, 'steps': 2.5}

for cname, keys, matkey, label in (
    ('roads_major', MAJOR, 'road_major', 'ROADS_MAJOR'),
    ('roads_minor', MINOR, 'road_minor', 'ROADS_MINOR'),
    ('paths', PATHS, 'path', 'PATHS'),
):
    selected = [w for w in cats['highway'] if w['tags'].get('highway') in keys]
    def rb(w, keys=keys):
        hw = w['tags']['highway']
        return ribbon_mesh(w['coords'], WIDTH.get(hw, 6), 0.03)
    made[cname] = collate(selected, rb, MATS[matkey], COL[cname], label)

# Railway
def rail_builder(w):
    return ribbon_mesh(w['coords'], 3.0, 0.035)
made['railway'] = collate(cats['railway'], rail_builder, MATS['rail'], COL['railway'], 'RAILWAYS')

# Other (piers, breakwaters, parking)
def other_builder(w):
    t = w['tags']
    if t.get('man_made') in ('pier', 'breakwater'):
        return ribbon_mesh(w['coords'], 5.0, 0.04)
    return poly_mesh(w['coords'], 0.015)
made['other'] = collate(cats['other'], other_builder, MATS['other'], COL['other'], 'PIERS_PARKING')

# Buildings by height band
bands = {'low': [], 'mid': [], 'high': []}
for w in cats['building']:
    h = height_of(w['tags'])
    band = 'low' if h <= 5 else 'mid' if h <= 15 else 'high'
    r = ring(w['coords'])
    if len(r) < 3:
        continue
    verts, faces = [], []
    n = len(r)
    base = 0
    for x, y in r:
        verts.append((x, y, 0))
    for x, y in r:
        verts.append((x, y, h))
    faces.append(tuple(base + i for i in range(n))[::-1])
    faces.append(tuple(base + n + i for i in range(n)))
    for i in range(n):
        j = (i + 1) % n
        faces.append((base + i, base + j, base + n + j, base + n + i))
    bands[band].append((verts, faces))
for band, items in bands.items():
    verts, faces = [], []
    for v, f in items:
        off = len(verts)
        verts.extend(v)
        faces.extend(tuple(off + i for i in face) for face in f)
    made['buildings_' + band] = mesh_object('BUILDINGS_' + band.upper(), verts, faces, MATS['building'], COL['buildings'])

# Lighting and world
sun_data = bpy.data.lights.new('SUN', 'SUN')
sun_data.energy = 2.0
sun = bpy.data.objects.new('SUN', sun_data)
sun.rotation_euler = (math.radians(50), math.radians(-20), math.radians(25))
sc.collection.objects.link(sun)
world = bpy.data.worlds.new('WORLD')
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (0.18, 0.20, 0.23, 1)
bg.inputs['Strength'].default_value = 1.0
sc.world = world

# Inspection views
def render_view(name, loc, target, lens):
    cd = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cd.clip_end = 50000.0
    cd.lens = lens
    sc.camera = cam
    sc.render.filepath = os.path.join(PREV, name + '.png')
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.cameras.remove(cd)
    return os.path.getsize(sc.render.filepath)

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 8
sc.render.resolution_x = 1000
sc.render.resolution_y = 650
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Standard'

views = {}
views['top'] = render_view('01_top', (-3000, 0, 6000), (-3000, 0, 0), 22)
views['sea_oblique'] = render_view('02_sea_oblique', (-3900, -3200, 800), (-3500, -300, 0), 28)
# Eye level on the longest road segment, looking along it
longest = None
for w in cats['highway']:
    cs = w['coords']
    length = sum(math.hypot(cs[i+1][0]-cs[i][0], cs[i+1][1]-cs[i][1]) for i in range(len(cs)-1))
    if longest is None or length > longest[0]:
        longest = (length, cs)
if longest:
    cs = longest[1]
    mid = cs[len(cs)//2]
    nxt = cs[min(len(cs)//2 + 1, len(cs)-1)]
    dx, dy = nxt[0]-mid[0], nxt[1]-mid[1]
    ln = math.hypot(dx, dy) or 1.0
    loc = (mid[0], mid[1], 1.7)
    tgt = (mid[0] + dx/ln*120, mid[1] + dy/ln*120, 2.0)
    views['road_eye'] = render_view('03_road_eye', loc, tgt, 25)

bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=False, export_yup=True)

result = {
    'source': SRC,
    'counts': doc['counts'],
    'objects': {k: (v.name if v else None) for k, v in made.items()},
    'blend': BLEND,
    'glb': GLB,
    'glb_bytes': os.path.getsize(GLB),
    'views': views,
    'preview_dir': PREV,
}
