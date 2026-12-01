"""Derive the sea edge from OSM building extents, lower the terrain there, and add water."""
import bpy, json, math, os
from mathutils import Vector

ROOT = '/home/akik/programing/project-ahborn/game-1'
DATA = os.path.join(ROOT, 'data', 'osm', 'oido_all_layers.json')
BLEND = os.path.join(ROOT, 'assets', 'blender', 'oido_final_map.blend')
GLB = os.path.join(ROOT, 'assets', 'models', 'oido_final_map.glb')
PREV = os.path.join(ROOT, 'assets', 'previews', 'oido_final_map_views')

bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
doc = json.load(open(DATA, encoding='utf-8'))
buildings = doc['categories']['building']

# Western coastline approximation: for each y band, take the leftmost building
edge = []
for y in range(-2200, 2400, 300):
    xs = []
    for w in buildings:
        ys = [c[1] for c in w['coords']]
        if y - 180 <= min(ys) <= y + 180 or y - 180 <= max(ys) <= y + 180 or (min(ys) <= y <= max(ys)):
            xs.extend(c[0] for c in w['coords'])
    edge.append((min(xs) - 220 if xs else -4300, y))

sea_poly = [(-6500, -3500)] + edge + [(-4300, 3000), (-6500, 3000)]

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

terrain = bpy.data.objects.get('TERRAIN_SRTM')
lowered = 0
if terrain:
    for v in terrain.data.vertices:
        if inside((v.co.x, v.co.y), sea_poly):
            v.co.z = -0.6
            lowered += 1
    terrain.data.update()

old = bpy.data.objects.get('SEA_SURFACE')
if old:
    bpy.data.objects.remove(old, do_unlink=True)

verts = [(x, y, 0.0) for x, y in sea_poly]
faces = [tuple(range(len(verts)))]
mesh = bpy.data.meshes.new('SEA_SURFACE')
mesh.from_pydata(verts, [], faces)
mesh.update()
uv = mesh.uv_layers.new(name='UVMap')
for i, (x, y) in enumerate(sea_poly):
    uv.data[i].uv = (x / 8.0, y / 8.0)
mesh.materials.append(bpy.data.materials['M_Real_Water'])
sea = bpy.data.objects.new('SEA_SURFACE', mesh)
sc.collection.objects.link(sea)

sun = bpy.data.objects.get('SUN')
if sun:
    sun.data.energy = 1.2
bg = sc.world.node_tree.nodes.get('Background')
bg.inputs['Strength'].default_value = 0.55

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 12
sc.render.resolution_x = 1000
sc.render.resolution_y = 650
sc.render.image_settings.file_format = 'PNG'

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
    'road_eye': render_view('03_road_eye', (-2500, -600, 12), (-1900, 200, 12), 25),
}
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=False, export_yup=True)
result = {'sea_polygon_pts': len(sea_poly), 'terrain_vertices_lowered': lowered,
          'views': views, 'glb_bytes': os.path.getsize(GLB)}
