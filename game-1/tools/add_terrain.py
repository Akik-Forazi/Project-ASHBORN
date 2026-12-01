"""Add SRTM terrain and drape all map geometry onto it, then re-render."""
import bpy, json, math, os
from mathutils import Vector

ROOT = '/home/akik/programing/project-ahborn/game-1'
DEM = os.path.join(ROOT, 'data', 'osm', 'oido_dem.json')
DATA = os.path.join(ROOT, 'data', 'osm', 'oido_all_layers.json')
BLEND = os.path.join(ROOT, 'assets', 'blender', 'oido_final_map.blend')
GLB = os.path.join(ROOT, 'assets', 'models', 'oido_final_map.glb')
PREV = os.path.join(ROOT, 'assets', 'previews', 'oido_final_map_views')
os.makedirs(PREV, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'assets', 'blender', 'oido_textured_map.blend'))
sc = bpy.context.scene
sc.name = 'OIDO_FINAL_MAP'

dem = json.load(open(DEM, encoding='utf-8'))
lon0, lat0 = 126.74, 37.345
m_lon = 111320.0 * math.cos(math.radians(lat0))
m_lat = 110540.0
LON_MIN, LON_MAX = dem['lon_min'], dem['lon_max']
LAT_MIN, LAT_MAX = dem['lat_min'], dem['lat_max']
NX, NY = dem['nx'], dem['ny']
grid = dem['elev']

def elev_at(x, y):
    lon = lon0 + x / m_lon
    lat = lat0 + y / m_lat
    gx = (lon - LON_MIN) / (LON_MAX - LON_MIN) * (NX - 1)
    gy = (LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * (NY - 1)
    gx = min(max(gx, 0.0), NX - 1.001)
    gy = min(max(gy, 0.0), NY - 1.001)
    i, j = int(gx), int(gy)
    fx, fy = gx - i, gy - j
    a = grid[j][i] * (1 - fx) + grid[j][i + 1] * fx
    b = grid[j + 1][i] * (1 - fx) + grid[j + 1][i + 1] * fx
    return a * (1 - fy) + b * fy

# Remove the flat ground, build a real terrain grid
old = bpy.data.objects.get('GROUND_BASE')
if old:
    bpy.data.objects.remove(old, do_unlink=True)

verts, faces, uvs = [], [], []
for j in range(NY):
    lat = LAT_MIN + (NY - 1 - j) / (NY - 1) * (LAT_MAX - LAT_MIN)
    for i in range(NX):
        lon = LON_MIN + i / (NX - 1) * (LON_MAX - LON_MIN)
        x = (lon - lon0) * m_lon
        y = (lat - lat0) * m_lat
        verts.append((x, y, grid[j][i]))
        uvs.append((x / 8.0, y / 8.0))
for j in range(NY - 1):
    for i in range(NX - 1):
        a = j * NX + i
        faces.append((a, a + 1, a + NX + 1, a + NX))

mesh = bpy.data.meshes.new('TERRAIN_SRTM')
mesh.from_pydata(verts, [], faces)
mesh.update()
uv = mesh.uv_layers.new(name='UVMap')
for idx, coord in enumerate(uvs):
    uv.data[idx].uv = coord
mesh.materials.append(bpy.data.materials['M_Ground_Grass'])
terrain = bpy.data.objects.new('TERRAIN_SRTM', mesh)
sc.collection.objects.link(terrain)

# Drape every other mesh onto the terrain
draped = 0
for o in sc.objects:
    if o.type != 'MESH' or o == terrain:
        continue
    for v in o.data.vertices:
        v.co.z += elev_at(v.co.x, v.co.y)
    o.data.update()
    draped += 1

# Rebalance lighting so textures keep their colour
sun = bpy.data.objects.get('SUN')
if sun:
    sun.data.energy = 1.25
    sun.data.color = (1.0, 0.96, 0.90)
bg = sc.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (0.26, 0.32, 0.40, 1)
bg.inputs['Strength'].default_value = 0.55
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = -0.2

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

e_sea = elev_at(-3900, -3200)
e_top = elev_at(-3000, 0)
views = {
    'top': render_view('01_top', (-3000, 0, 6000 + e_top), (-3000, 0, 0), 22),
    'sea_oblique': render_view('02_sea_oblique', (-3900, -3200, 900 + e_sea), (-3500, -300, 0), 28),
}
doc = json.load(open(DATA, encoding='utf-8'))
longest = None
for w in doc['categories']['highway']:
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
    e = elev_at(mid[0], mid[1])
    loc = (mid[0], mid[1], e + 1.7)
    tgt = (mid[0] + dx/ln*120, mid[1] + dy/ln*120, e + 2.0)
    views['road_eye'] = render_view('03_road_eye', loc, tgt, 25)

bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=False, export_yup=True)
result = {'blend': BLEND, 'glb': GLB, 'glb_bytes': os.path.getsize(GLB),
          'terrain_verts': len(verts), 'draped_meshes': draped,
          'elev_range': [min(grid[j][i] for j in range(NY) for i in range(NX)),
                         max(grid[j][i] for j in range(NY) for i in range(NX))],
          'views': views}
