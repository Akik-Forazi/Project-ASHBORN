"""Import extracted OSM building polygons into the connected Blender session.

Run through Blender MCP `execute_blender_code` with:
    exec(open('/home/akik/programing/project-ahborn/game-1/tools/import_osm_to_blender.py').read())

Reads the compact JSON produced by the OSM extraction script. Coordinates are
metres in a local tangent plane (x=east, y=north) around the projection centre
recorded in the JSON. Buildings are merged into a few meshes by height band so
thousands of footprints do not create thousands of objects.
"""
import bpy
import json
import os

SRC = '/home/akik/programing/project-ahborn/game-1/data/osm/oido_buildings.json'
ROOT = '/home/akik/programing/project-ahborn/game-1'
BLEND = os.path.join(ROOT, 'assets', 'blender', 'oido_osm_buildings.blend')
GLB = os.path.join(ROOT, 'assets', 'models', 'oido_osm_buildings.glb')
PREVIEW = os.path.join(ROOT, 'assets', 'previews', 'oido_osm_buildings_overview.png')
COLL_NAME = 'OSM_OIDO_BUILDINGS'
MAX_BUILDINGS = 1500

with open(SRC, encoding='utf-8') as fh:
    doc = json.load(fh)

buildings = doc['categories']['building'][:MAX_BUILDINGS]
center = (doc['projection']['lon0'], doc['projection']['lat0'])

existing = bpy.data.collections.get(COLL_NAME)
if existing:
    for obj in list(existing.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(existing)
col = bpy.data.collections.new(COLL_NAME)
bpy.context.scene.collection.children.link(col)

def height_of(tags):
    try:
        if 'height' in tags:
            return min(max(float(tags['height']), 2.5), 60.0)
        if 'building:levels' in tags:
            return min(max(float(tags['building:levels']) * 3.0, 2.5), 60.0)
    except (ValueError, TypeError):
        pass
    return 7.0

buckets = {4: [], 8: [], 16: [], 30: []}
for b in buildings:
    h = height_of(b['tags'])
    key = 4 if h <= 5 else 8 if h <= 11 else 16 if h <= 22 else 30
    buckets[key].append((b['coords'], h))

mat = bpy.data.materials.new('M_OSM_Building')
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value = (0.55, 0.57, 0.60, 1)
bsdf.inputs['Roughness'].default_value = 0.9

made = []
for key, items in buckets.items():
    if not items:
        continue
    verts, faces = [], []
    for coords, h in items:
        ring = []
        for x, y in coords:
            if ring and abs(x - ring[-1][0]) < 0.01 and abs(y - ring[-1][1]) < 0.01:
                continue
            ring.append((x, y))
        if len(ring) < 3:
            continue
        base = len(verts)
        for x, y in ring:
            verts.append((x, y, 0.0))
        for x, y in ring:
            verts.append((x, y, h))
        n = len(ring)
        faces.append(tuple(base + i for i in range(n))[::-1])
        faces.append(tuple(base + n + i for i in range(n)))
        for i in range(n):
            j = (i + 1) % n
            faces.append((base + i, base + j, base + n + j, base + n + i))
    if not verts:
        continue
    mesh = bpy.data.meshes.new('OSM_Buildings_%dm' % key)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new('OSM_BUILDINGS_%dm' % key, mesh)
    col.objects.link(obj)
    made.append(obj.name)

# Overview render
sc = bpy.context.scene
old_cam = sc.camera
cam_data = bpy.data.cameras.new('CAM_OSM_OVERVIEW')
cam = bpy.data.objects.new('CAM_OSM_OVERVIEW', cam_data)
col.objects.link(cam)
cam.location = (-3000.0, -1200.0, 5200.0)  # relative plane coords
from mathutils import Vector
target = Vector((-3000.0, 0.0, 0.0))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam_data.lens = 18
sc.camera = cam
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 8
sc.render.resolution_x = 960
sc.render.resolution_y = 540
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = PREVIEW
bpy.ops.render.render(write_still=True)
sc.camera = old_cam

os.makedirs(os.path.dirname(BLEND), exist_ok=True)
os.makedirs(os.path.dirname(GLB), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=False, export_yup=True)
result = {
    'source': SRC,
    'center_lonlat': list(center),
    'buildings_imported': len(buildings),
    'objects': made,
    'blend': BLEND,
    'glb': GLB,
    'preview': PREVIEW,
}
