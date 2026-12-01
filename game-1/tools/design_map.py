"""Design pass: wider roads + sidewalks, varied buildings, trees, street lights, containers.

Run through Blender MCP:
    exec(compile(open('/home/akik/programing/project-ahborn/game-1/tools/design_map.py').read(), 'design_map.py', 'exec'), globals())
"""
import bpy, json, math, os, random
from mathutils import Vector

ROOT = '/home/akik/programing/project-ahborn/game-1'
DATA = os.path.join(ROOT, 'data', 'osm', 'oido_all_layers.json')
TEX = os.path.join(ROOT, 'assets', 'textures')
BLEND = os.path.join(ROOT, 'assets', 'blender', 'oido_designed_map.blend')
GLB = os.path.join(ROOT, 'assets', 'models', 'oido_designed_map.glb')
PREV = os.path.join(ROOT, 'assets', 'previews', 'oido_designed_map_views')
os.makedirs(PREV, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'assets', 'blender', 'oido_final_map.blend'))
sc = bpy.context.scene
sc.name = 'OIDO_DESIGNED_MAP'
doc = json.load(open(DATA, encoding='utf-8'))
cats = doc['categories']
rng = random.Random(7)

# ---------- cleanup old generated layers ----------
for prefix in ('ROADS_MAJOR','ROADS_MINOR','PATHS','ROAD_MARKINGS','SIDEWALKS',
               'BUILDINGS_','ROOF_PARAPETS','TREES','STREET_LIGHTS','CONTAINERS','Rooftop'):
    for o in list(sc.objects):
        if o.name.startswith(prefix):
            bpy.data.objects.remove(o, do_unlink=True)

def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        sc.collection.children.link(c)
    return c

C_ROADS = coll('03_ROADS_MAJOR')
C_MINOR = coll('04_ROADS_MINOR')
C_BUILD = coll('07_BUILDINGS')
C_DETAIL = coll('09_DESIGN_DETAILS')
C_VEG = coll('10_VEGETATION')

def img(name):
    return bpy.data.images.load(os.path.join(TEX, name + '.png'), check_existing=True)

I = {k: img(k) for k in ('asphalt','concrete','grass','roof','roof_tiles','sand','water',
                         'facade','facade_brick','facade_glass','facade_old')}

def textured(name, image, rough=0.85, color=(1,1,1,1)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = color
    b.inputs['Roughness'].default_value = rough
    t = m.node_tree.nodes.new('ShaderNodeTexImage')
    t.image = image
    m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    return m

def plain(name, color, rough=0.8, emission=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = color
    b.inputs['Roughness'].default_value = rough
    if emission:
        b.inputs['Emission Color'].default_value = emission
        b.inputs['Emission Strength'].default_value = 2.0
    return m

MAT_ROAD = textured('M_Design_Road', I['asphalt'], 0.9)
MAT_ROAD2 = textured('M_Design_Road2', I['asphalt'], 0.9, (0.9,0.9,0.9,1))
MAT_PATH = textured('M_Design_Path', I['sand'])
MAT_WALK = textured('M_Design_Sidewalk', I['concrete'])
MAT_MARK = plain('M_Design_Markings', (0.9,0.88,0.78,1))
MAT_STYLES = {
    0: textured('M_Style_Concrete', I['facade']),
    1: textured('M_Style_Brick', I['facade_brick']),
    2: textured('M_Style_Glass', I['facade_glass']),
    3: textured('M_Style_Old', I['facade_old']),
}
MAT_ROOFS = {
    0: textured('M_Roof_Gravel', I['roof']),
    1: textured('M_Roof_Tiles', I['roof_tiles']),
    2: textured('M_Roof_Dark', I['roof'], color=(0.6,0.6,0.6,1)),
    3: textured('M_Roof_Rust', I['roof_tiles'], color=(0.75,0.6,0.55,1)),
}
MAT_TRUNK = plain('M_Tree_Trunk', (0.24,0.16,0.10,1))
MAT_LEAF1 = plain('M_Tree_Leaf_A', (0.16,0.34,0.14,1))
MAT_LEAF2 = plain('M_Tree_Leaf_B', (0.22,0.42,0.18,1))
MAT_POLE = plain('M_Streetlight_Pole', (0.25,0.27,0.29,1))
MAT_LAMP = plain('M_Streetlight_Lamp', (1,0.9,0.65,1), emission=(1,0.85,0.5,1))
MAT_CONTAINERS = [
    plain('M_Container_Blue', (0.13,0.28,0.45,1)),
    plain('M_Container_Rust', (0.52,0.25,0.14,1)),
    plain('M_Container_Green', (0.16,0.36,0.25,1)),
    plain('M_Container_Yellow', (0.55,0.45,0.13,1)),
]

def uv_planar(obj, scale=8.0):
    mesh = obj.data
    uv = mesh.uv_layers.get('UVMap') or mesh.uv_layers.new(name='UVMap')
    mw = obj.matrix_world
    for poly in mesh.polygons:
        nx, ny, nz = poly.normal
        for li in poly.loop_indices:
            v = mw @ mesh.vertices[mesh.loops[li].vertex_index].co
            if abs(nz) > 0.7:
                uv.data[li].uv = (v.x / scale, v.y / scale)
            elif abs(nx) > abs(ny):
                uv.data[li].uv = (v.y / scale, v.z / (scale*0.6))
            else:
                uv.data[li].uv = (v.x / scale, v.z / (scale*0.6))

def make_obj(name, verts, faces, mat, target, uv=True, scale=8.0):
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.update()
    m.materials.append(mat)
    o = bpy.data.objects.new(name, m)
    target.objects.link(o)
    if uv:
        uv_planar(o, scale)
    return o

def ribbon(coords, width, z=0.0):
    left, right = [], []
    for i, (x, y) in enumerate(coords):
        p = coords[i-1] if i > 0 else coords[i]
        n = coords[i+1] if i < len(coords)-1 else coords[i]
        dx, dy = n[0]-p[0], n[1]-p[1]
        ln = math.hypot(dx,dy) or 1
        nx, ny = -dy/ln, dx/ln
        left.append((x+nx*width/2, y+ny*width/2, z))
        right.append((x-nx*width/2, y-ny*width/2, z))
    v = left + right
    f = [(i, i+1, len(left)+i+1, len(left)+i) for i in range(len(left)-1)]
    return v, f

def offset_line(coords, d):
    out = []
    for i, (x, y) in enumerate(coords):
        p = coords[i-1] if i > 0 else coords[i]
        n = coords[i+1] if i < len(coords)-1 else coords[i]
        dx, dy = n[0]-p[0], n[1]-p[1]
        ln = math.hypot(dx,dy) or 1
        out.append((x - dy/ln*d, y + dx/ln*d))
    return out

# ---------- roads, sidewalks, markings, street lights ----------
WIDTH = {'motorway':38,'trunk':34,'primary':28,'secondary':22,'tertiary':18,
         'residential':13,'unclassified':11,'living_street':10,'service':9,
         'footway':3,'path':3,'pedestrian':5,'cycleway':4,'steps':3}
MAJOR = {'motorway','trunk','primary','secondary','tertiary'}
MINOR = {'residential','unclassified','living_street','service'}
PATHS = {'footway','path','pedestrian','cycleway','steps'}

def build_roads(keys, mat, name, target):
    vv, ff = [], []
    for w in cats['highway']:
        hw = w['tags'].get('highway')
        if hw not in keys:
            continue
        v, f = ribbon(w['coords'], WIDTH.get(hw, 10), 0.04)
        off = len(vv); vv += v; ff += [tuple(off+i for i in face) for face in f]
    return make_obj(name, vv, ff, mat, target, scale=10)

build_roads(MAJOR, MAT_ROAD, 'ROADS_MAJOR', C_ROADS)
build_roads(MINOR, MAT_ROAD2, 'ROADS_MINOR', C_MINOR)
build_roads(PATHS, MAT_PATH, 'PATHS', C_MINOR)

# Sidewalks along major roads
sv, sf = [], []
for w in cats['highway']:
    if w['tags'].get('highway') not in MAJOR:
        continue
    hw = w['tags']['highway']
    half = WIDTH[hw]/2 + 2.0
    for side in (1, -1):
        v, f = ribbon(offset_line(w['coords'], half*side), 3.5, 0.06)
        off = len(sv); sv += v; sf += [tuple(off+i for i in face) for face in f]
make_obj('SIDEWALKS', sv, sf, MAT_WALK, C_DETAIL, scale=6)

# Lane markings
mv, mf = [], []
for w in cats['highway']:
    if w['tags'].get('highway') not in MAJOR:
        continue
    cs = w['coords']
    for i in range(len(cs)-1):
        x1,y1 = cs[i]; x2,y2 = cs[i+1]
        L = math.hypot(x2-x1, y2-y1)
        if L < 1: continue
        dx,dy = (x2-x1)/L, (y2-y1)/L
        nx,ny = -dy, dx
        t = 0.0
        while t < L:
            a, b = t, min(t+6, L)
            if b-a > 1:
                base = len(mv)
                mv.extend([(x1+dx*a+nx*.18, y1+dy*a+ny*.18, 0.075),
                           (x1+dx*a-nx*.18, y1+dy*a-ny*.18, 0.075),
                           (x1+dx*b-nx*.18, y1+dy*b-ny*.18, 0.075),
                           (x1+dx*b+nx*.18, y1+dy*b+ny*.18, 0.075)])
                mf.append((base,base+1,base+2,base+3))
            t += 14
make_obj('ROAD_MARKINGS', mv, mf, MAT_MARK, C_DETAIL, uv=False)

# Street lights along major roads, every ~80 m
lv, lf = [], []
for w in cats['highway']:
    if w['tags'].get('highway') not in MAJOR:
        continue
    cs = w['coords']
    acc = 0.0
    for i in range(len(cs)-1):
        x1,y1 = cs[i]; x2,y2 = cs[i+1]
        L = math.hypot(x2-x1, y2-y1)
        if L < 1: continue
        for d in (70.0,):
            acc += L
            if acc < d: continue
            acc = 0.0
            t = min(d/L, 1.0)
            if t >= 1: continue
            x = x1 + (x2-x1)*t; y = y1 + (y2-y1)*t
            if rng.random() > 0.35: continue
            px, py = x + 8.0, y + 8.0
            base = len(lv)
            # pole (4 sides)
            for k in range(4):
                a = k*math.tau/4
                lv.append((px+0.14*math.cos(a), py+0.14*math.sin(a), 0))
            for k in range(4):
                a = k*math.tau/4
                lv.append((px+0.14*math.cos(a), py+0.14*math.sin(a), 7.0))
            for k in range(4):
                lf.append((base+k, base+(k+1)%4, base+4+(k+1)%4, base+4+k))
            # lamp head
            hb = len(lv)
            for dx2,dy2,h in ((-1.0,-0.5,7.0),(1.0,-0.5,7.0),(1.0,0.5,7.0),(-1.0,0.5,7.0),
                              (-1.0,-0.5,7.3),(1.0,-0.5,7.3),(1.0,0.5,7.3),(-1.0,0.5,7.3)):
                lv.append((px+dx2, py+dy2, h))
            lf.extend([(hb,hb+1,hb+2,hb+3),(hb+4,hb+5,hb+6,hb+7),
                       (hb,hb+1,hb+5,hb+4),(hb+1,hb+2,hb+6,hb+5),
                       (hb+2,hb+3,hb+7,hb+6),(hb+3,hb,hb+4,hb+7)])
pole_mesh = bpy.data.meshes.new('STREET_LIGHT_POLES')
pole_mesh.from_pydata(lv, [], lf)
pole_mesh.update()
pole_mesh.materials.append(MAT_POLE)
pole_mesh.materials.append(MAT_LAMP)
# second material on lamp head faces - approximate by alternating via material_index
for poly in pole_mesh.polygons:
    if poly.index % 12 >= 6:
        poly.material_index = 1
o = bpy.data.objects.new('STREET_LIGHTS', pole_mesh)
C_DETAIL.objects.link(o)

# ---------- buildings: 4 styles, varied roofs, rooftop boxes ----------
def height_of(t):
    try:
        if 'height' in t: return min(max(float(t['height']),3),70)
        if 'building:levels' in t: return min(max(float(t['building:levels'])*3.2,3),70)
    except (ValueError,TypeError): pass
    return 8.0

building_groups = {}
for style in range(4):
    for band in ('low','high'):
        building_groups[(style,band)] = ([], [])

para_v, para_f = [], []
hvac_v, hvac_f = [], []
gable_v, gable_f = [], []
for w in cats['building']:
    r = []
    for x,y in w['coords']:
        if not r or abs(x-r[-1][0])>0.01 or abs(y-r[-1][1])>0.01:
            r.append((x,y))
    if len(r) < 3: continue
    h = height_of(w['tags'])
    style = w['id'] % 4
    band = 'low' if h <= 18 else 'high'
    vv, ff = building_groups[(style,band)]
    base = len(vv); n = len(r)
    for x,y in r: vv.append((x,y,0))
    for x,y in r: vv.append((x,y,h))
    ff.append(tuple(base+i for i in range(n))[::-1])
    ff.append(tuple(base+n+i for i in range(n)))
    for i in range(n):
        j=(i+1)%n
        ff.append((base+i,base+j,base+n+j,base+n+i))
    # roof treatment
    if h <= 14 and w['id'] % 5 == 0:
        # gable roof along longest axis
        pts = list(r)
        ia = max(range(n), key=lambda i: math.hypot(pts[(i+1)%n][0]-pts[i][0], pts[(i+1)%n][1]-pts[i][1]))
        a, b = pts[ia], pts[(ia+1)%n]
        dx,dy = b[0]-a[0], b[1]-a[1]
        L = math.hypot(dx,dy)
        nx,ny = -dy/L, dx/L
        mid = ((a[0]+b[0])/2, (a[1]+b[1])/2)
        gb = len(gable_v)
        gable_v.extend([(a[0]+nx*10,a[1]+ny*10,h), (b[0]+nx*10,b[1]+ny*10,h),
                        (b[0]-nx*10,b[1]-ny*10,h), (a[0]-nx*10,a[1]-ny*10,h),
                        (mid[0]+nx*10,mid[1]+ny*10,h+4)])
        gable_f.extend([(gb,gb+1,gb+4),(gb+1,gb+2,gb+4),(gb+2,gb+3,gb+4),(gb+3,gb,gb+4)])
    else:
        # parapet
        for i in range(n):
            x1,y1=r[i]; x2,y2=r[(i+1)%n]
            dx,dy=x2-x1,y2-y1
            L=math.hypot(dx,dy)
            if L<1: continue
            nx,ny=-dy/L*.25,dx/L*.25
            pb=len(para_v)
            para_v.extend([(x1+nx,y1+ny,h),(x1-nx,y1-ny,h),(x2-nx,y2-ny,h),(x2+nx,y2+ny,h),
                           (x1+nx,y1+ny,h+.6),(x1-nx,y1-ny,h+.6),(x2-nx,y2-ny,h+.6),(x2+nx,y2+ny,h+.6)])
            para_f.extend([(pb,pb+1,pb+5,pb+4),(pb+1,pb+2,pb+6,pb+5),
                           (pb+2,pb+3,pb+7,pb+6),(pb+3,pb,pb+4,pb+7),(pb+4,pb+5,pb+6,pb+7)])
    # rooftop HVAC
    if h > 12 and w['id'] % 7 == 0:
        cx = sum(p[0] for p in r)/n; cy = sum(p[1] for p in r)/n
        hb = len(hvac_v)
        for dx,dy,dz in ((-2,-2,0),(2,-2,0),(2,2,0),(-2,2,0),(-2,-2,2),(2,-2,2),(2,2,2),(-2,2,2)):
            hvac_v.append((cx+dx,cy+dy,h+dz))
        hvac_f.extend([(hb,hb+1,hb+2,hb+3),(hb+4,hb+5,hb+6,hb+7),
                       (hb,hb+1,hb+5,hb+4),(hb+1,hb+2,hb+6,hb+5),
                       (hb+2,hb+3,hb+7,hb+6),(hb+3,hb,hb+4,hb+7)])

for (style,band),(vv,ff) in building_groups.items():
    if not vv: continue
    o = make_obj('BUILDINGS_%s_%d' % (band.upper(),style), vv, ff, MAT_STYLES[style], C_BUILD, scale=6)
    m = o.data
    m.materials.append(MAT_ROOFS[style])
    for poly in m.polygons:
        if abs(poly.normal.z) > 0.7:
            poly.material_index = 1
if para_v:
    make_obj('ROOF_PARAPETS', para_v, para_f, MAT_ROOFS[0], C_DETAIL, scale=5)
if gable_v:
    make_obj('GABLE_ROOFS', gable_v, gable_f, MAT_ROOFS[1], C_DETAIL, scale=5)
if hvac_v:
    make_obj('ROOFTOP_HVAC', hvac_v, hvac_f, MAT_POLE, C_DETAIL, uv=False)

# ---------- trees: dense, rejection-sampled ----------
building_boxes = []
for w in cats['building']:
    xs=[c[0] for c in w['coords']]; ys=[c[1] for c in w['coords']]
    building_boxes.append((min(xs)-2,max(xs)+2,min(ys)-2,max(ys)+2))

def blocked(x,y):
    for x0,x1,y0,y1 in building_boxes:
        if x0<=x<=x1 and y0<=y<=y1: return True
    return False

tv, tf = [], []
trees = 0
green_polys = [w for w in cats['landuse'] if w['tags'].get('landuse') in ('grass','forest','farmyard')]
def add_tree(x,y,scale):
    global trees
    trees += 1
    base = len(tv)
    for k in range(5):
        a = k*math.tau/5
        tv.append((x+0.2*math.cos(a),y+0.2*math.sin(a),0))
    for k in range(5):
        a = k*math.tau/5
        tv.append((x+0.2*math.cos(a),y+0.2*math.sin(a),3.0*scale))
    for k in range(5):
        tf.append((base+k,base+(k+1)%5,base+5+(k+1)%5,base+5+k))
    cb = len(tv)
    rad = 2.2*scale
    for k in range(6):
        a=k*math.tau/6
        tv.append((x+rad*math.cos(a),y+rad*math.sin(a),2.4*scale))
    tv.append((x,y,7.5*scale))
    for k in range(6):
        tf.append((cb+k,cb+(k+1)%6,cb+6))

for w in green_polys:
    xs=[c[0] for c in w['coords']]; ys=[c[1] for c in w['coords']]
    for _ in range(160):
        x=rng.uniform(min(xs),max(xs)); y=rng.uniform(min(ys),max(ys))
        if not blocked(x,y): add_tree(x,y,rng.uniform(1.2,2.2))
# roadside trees
for w in cats['highway']:
    if w['tags'].get('highway') not in MAJOR|MINOR: continue
    for i in range(0,len(w['coords'])-1,2):
        x,y = w['coords'][i]
        if rng.random()>0.45: continue
        for side in (-1,1):
            if rng.random()<0.4: continue
            tx,ty = x+rng.uniform(9,16)*side, y+rng.uniform(9,16)*side
            if not blocked(tx,ty): add_tree(tx,ty,rng.uniform(1.0,1.8))
if tv:
    o = make_obj('TREES', tv, tf, MAT_LEAF1, C_VEG, uv=False)
    o.data.materials.append(MAT_TRUNK)
    o.data.materials.append(MAT_LEAF2)
    for poly in o.data.polygons:
        if poly.index % 13 in (0,1,2,3,4): poly.material_index = 1
        elif poly.index % 13 in (5,6,7,8,9): poly.material_index = 2

# ---------- containers in industrial areas ----------
cv, cf = [], []
for w in cats['landuse']:
    if w['tags'].get('landuse') not in ('industrial','port','warehouse'): continue
    xs=[c[0] for c in w['coords']]; ys=[c[1] for c in w['coords']]
    for _ in range(8):
        x=rng.uniform(min(xs)+5,max(xs)-5); y=rng.uniform(min(ys)+5,max(ys)-5)
        if blocked(x,y): continue
        for stack in range(1 if rng.random()<.7 else 2):
            h=2.6*(stack+1)
            base=len(cv)
            for dx,dy,dz in ((-3,-1.2,0),(3,-1.2,0),(3,1.2,0),(-3,1.2,0),
                             (-3,-1.2,h),(3,-1.2,h),(3,1.2,h),(-3,1.2,h)):
                cv.append((x+dx,y+dy,dz))
            cf.extend([(base,base+1,base+2,base+3),(base+4,base+5,base+6,base+7),
                       (base,base+1,base+5,base+4),(base+1,base+2,base+6,base+5),
                       (base+2,base+3,base+7,base+6),(base+3,base,base+4,base+7)])
if cv:
    o = make_obj('CONTAINERS', cv, cf, MAT_CONTAINERS[0], C_DETAIL, uv=False)
    for m in MAT_CONTAINERS[1:]: o.data.materials.append(m)
    for poly in o.data.polygons:
        poly.material_index = (poly.index//6) % 4

# ---------- render + save ----------
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=12
sc.render.resolution_x=1000; sc.render.resolution_y=650
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'

def render(name, loc, target, lens):
    cd=bpy.data.cameras.new(name); cam=bpy.data.objects.new(name,cd)
    sc.collection.objects.link(cam)
    cam.location=loc; cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    cd.clip_end=50000.0; cd.lens=lens; sc.camera=cam
    fp=os.path.join(PREV,name+'.png'); sc.render.filepath=fp
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam,do_unlink=True); bpy.data.cameras.remove(cd)
    return os.path.getsize(fp)

views={
 'top':render('01_top',(-3000,0,5200),(-3000,0,0),24),
 'city_oblique':render('02_city_oblique',(-2600,-1700,750),(-2800,200,0),30),
 'street_eye':render('03_street_eye',(-2600,-500,14),(-2100,300,14),25),
}
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.gltf(filepath=GLB,export_format='GLB',use_selection=False,export_yup=True)
result={'blend':BLEND,'glb':GLB,'glb_bytes':os.path.getsize(GLB),'trees':trees,
        'buildings':len(cats['building']),
        'views':views}
