"""Procedural dense Korean-style waterfront city district.

Generates a self-contained 1.2 km x 1.2 km city with real facade geometry,
roads, sidewalks, crossings, street furniture, traffic, parks and waterfront.
Uses Poly Haven CC0 PBR texture sets when available.
Run via Blender MCP execute_blender_code.
"""
import bpy, math, os, random
from mathutils import Vector

ROOT = '/home/akik/programing/project-ahborn/game-1'
PBR = os.path.join(ROOT, 'assets', 'pbr')
BLEND = os.path.join(ROOT, 'assets', 'blender', 'city_district.blend')
GLB = os.path.join(ROOT, 'assets', 'models', 'city_district.glb')
PREV = os.path.join(ROOT, 'assets', 'previews', 'city_district_views')
os.makedirs(PREV, exist_ok=True)
R = random.Random(20261126)

bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
sc = bpy.context.scene
sc.name = 'CITY_DISTRICT'
sc.unit_settings.system = 'METRIC'

# ---------------- materials ----------------
def pbr_material(name, set_id, fallback, rough=0.8, uv_scale=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = fallback
    b.inputs['Roughness'].default_value = rough
    d = os.path.join(PBR, set_id + '_diff.jpg')
    n = os.path.join(PBR, set_id + '_nor.jpg')
    rr = os.path.join(PBR, set_id + '_rough.jpg')
    if os.path.exists(d):
        t = m.node_tree.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(d, check_existing=True)
        m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if os.path.exists(n):
        t = m.node_tree.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(n, check_existing=True)
        t.image.colorspace_settings.name = 'Non-Color'
        nm = m.node_tree.nodes.new('ShaderNodeNormalMap')
        m.node_tree.links.new(t.outputs['Color'], nm.inputs['Color'])
        m.node_tree.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    if os.path.exists(rr):
        t = m.node_tree.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(rr, check_existing=True)
        t.image.colorspace_settings.name = 'Non-Color'
        m.node_tree.links.new(t.outputs['Color'], b.inputs['Roughness'])
    return m

def simple(name, color, rough=0.7, metal=0.0, emission=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = color
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emission:
        b.inputs['Emission Color'].default_value = emission
        b.inputs['Emission Strength'].default_value = 1.8
    return m

MAT = {
 'road': pbr_material('City_Asphalt', 'asphalt_01', (0.09,0.10,0.11,1), 0.95),
 'walk': pbr_material('City_Pavement', 'concrete_pavement_02', (0.48,0.49,0.50,1), 0.9),
 'wall0': pbr_material('City_ConcreteWall', 'concrete_block_wall_02', (0.55,0.56,0.58,1), 0.85),
 'wall1': pbr_material('City_PlasterWall', 'grey_plaster_02', (0.62,0.63,0.65,1), 0.85),
 'wall2': pbr_material('City_BrickWall', 'brick_4', (0.45,0.32,0.28,1), 0.9),
 'roof': pbr_material('City_RoofTiles', 'clay_roof_tiles_02', (0.35,0.25,0.22,1), 0.9),
 'grass': pbr_material('City_Grass', 'grass_ground', (0.18,0.32,0.14,1), 0.95),
 'metal': pbr_material('City_Metal', 'metal_plate_02', (0.32,0.34,0.37,1), 0.6),
 'glass': simple('City_Glass', (0.10,0.18,0.24,1), 0.15, 0.5),
 'glass_lit': simple('City_GlassLit', (0.55,0.46,0.26,1), 0.3, 0.1, (0.8,0.6,0.3,1)),
 'frame': simple('City_Frame', (0.16,0.17,0.19,1), 0.6, 0.3),
 'concrete': simple('City_ConcreteDetail', (0.52,0.53,0.55,1), 0.9),
 'mark': simple('City_Markings', (0.9,0.88,0.78,1), 0.8),
 'lamp': simple('City_Lamp', (1,0.9,0.65,1), 0.3, 0, (1,0.85,0.5,1)),
 'trunk': simple('City_Trunk', (0.24,0.16,0.10,1), 0.95),
 'leaf': simple('City_Leaf', (0.16,0.35,0.16,1), 0.95),
 'leaf2': simple('City_Leaf2', (0.23,0.43,0.19,1), 0.95),
 'water': simple('City_Water', (0.07,0.19,0.27,1), 0.25, 0.15),
 'sign': simple('City_Sign', (0.85,0.25,0.2,1), 0.5, 0, (0.5,0.1,0.05,1)),
 'sign2': simple('City_Sign2', (0.15,0.4,0.8,1), 0.5, 0, (0.05,0.15,0.5,1)),
}
CAR_COLORS = [
 simple('City_CarRed', (0.55,0.09,0.08,1), 0.4, 0.2),
 simple('City_CarBlue', (0.08,0.2,0.45,1), 0.4, 0.2),
 simple('City_CarWhite', (0.75,0.76,0.78,1), 0.4, 0.2),
 simple('City_CarGrey', (0.25,0.27,0.3,1), 0.4, 0.2),
 simple('City_CarTaxi', (0.85,0.65,0.08,1), 0.4, 0.2),
 simple('City_CarBlack', (0.05,0.05,0.06,1), 0.4, 0.2),
]

# ---------------- geometry collectors ----------------
BUCK = {k: ([], []) for k in list(MAT.keys()) + ['car%d' % i for i in range(len(CAR_COLORS))]}

def add_quad(key, pts):
    v, f = BUCK[key]
    b = len(v)
    v.extend(pts)
    f.append(tuple(b + i for i in range(len(pts))))

def box(key, cx, cy, cz, sx, sy, sz, yaw=0.0):
    v, f = BUCK[key]
    b = len(v)
    cs, sn = math.cos(yaw), math.sin(yaw)
    for dx, dy, dz in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                       (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)):
        x = cx + dx*sx/2*cs - dy*sy/2*sn
        y = cy + dx*sx/2*sn + dy*sy/2*cs
        v.append((x,y,cz+dz*sz/2))
    f.extend([(b,b+1,b+2,b+3),(b+4,b+7,b+6,b+5),
              (b,b+4,b+5,b+1),(b+1,b+5,b+6,b+2),
              (b+2,b+6,b+7,b+3),(b+3,b+7,b+4,b)])

def cylinder(key, cx, cy, cz, rad, h, sides=8):
    v,f = BUCK[key]
    b=len(v)
    for k in range(sides):
        a=k*math.tau/sides
        v.append((cx+rad*math.cos(a), cy+rad*math.sin(a), cz))
    for k in range(sides):
        a=k*math.tau/sides
        v.append((cx+rad*math.cos(a), cy+rad*math.sin(a), cz+h))
    for k in range(sides):
        f.append((b+k, b+(k+1)%sides, b+sides+(k+1)%sides, b+sides+k))
    f.append(tuple(b+sides+k for k in range(sides)))

def strip(key, x1,y1,x2,y2, z=0.0, width=1.0):
    dx,dy=x2-x1,y2-y1
    L=math.hypot(dx,dy) or 1
    nx,ny=-dy/L*width/2,dx/L*width/2
    add_quad(key, [(x1+nx,y1+ny,z),(x2+nx,y2+ny,z),(x2-nx,y2-ny,z),(x1-nx,y1-ny,z)])

# ---------------- ground, sea, waterfront ----------------
box('grass', 0, 0, -0.5, 1400, 1400, 1.0)
box('water', 0, -760, -0.2, 1600, 320, 0.4)
box('concrete', 0, -595, 0.5, 1250, 12, 2.0)      # seawall
box('walk', 0, -565, 0.12, 1200, 45, 0.24)         # promenade
# promenade railing
for x in range(-580, 581, 12):
    box('frame', x, -587, 1.2, 0.12,0.12,2.4)
box('frame', 0, -587, 2.35, 1170, 0.12, 0.12)

# ---------------- roads ----------------
V_ROADS = [-500,-250,0,250,500]
H_ROADS = [-500,-250,0,250,500]
MAIN_V = [0, -500, 500]
MAIN_H = [-500, 0, 500]
for x in V_ROADS:
    w = 44 if x in MAIN_V else 26
    box('road', x, -10, 0.06, w, 1180, 0.12)
    for s in (-1,1):
        box('walk', x + s*(w/2+2.5), -10, 0.16, 5, 1180, 0.2)
for y in H_ROADS:
    w = 44 if y in MAIN_H else 26
    box('road', 0, y, 0.07, 1180, w, 0.12)
    for s in (-1,1):
        box('walk', 0, y + s*(w/2+2.5), 0.16, 1180, 5, 0.2)

# lane markings
for x in V_ROADS:
    w = 44 if x in MAIN_V else 26
    for y in range(-580, 560, 16):
        box('mark', x, y, 0.15, 0.3, 7, 0.02)
for y in H_ROADS:
    w = 44 if y in MAIN_H else 26
    for x in range(-580, 560, 16):
        box('mark', x, y, 0.15, 7, 0.3, 0.02)
# crosswalks at intersections
for x in V_ROADS:
    for y in H_ROADS:
        w = 44 if x in MAIN_V else 26
        for k in range(-3,4):
            box('mark', x + k*3.2, y + w/2 + 6, 0.16, 1.6, 7, 0.02)
            box('mark', x + k*3.2, y - w/2 - 6, 0.16, 1.6, 7, 0.02)

# ---------------- blocks and buildings ----------------
def building(cx, cy, w, d, floors, style, tower=False):
    wall = 'wall%d' % (style % 3)
    h = floors * 3.3
    box(wall, cx, cy, h/2, w, d, h)
    box('concrete', cx, cy, h+0.2, w+0.6, d+0.6, 0.4)
    # floor bands + glass strips
    for fl in range(floors):
        z = fl*3.3
        if fl > 0:
            box('concrete', cx, cy, z, w+0.35, d+0.35, 0.22)
        for side in range(4):
            if side == 0:
                px, py, ln, outward = cx, cy-d/2, w, (0,-1)
            elif side == 1:
                px, py, ln, outward = cx, cy+d/2, w, (0,1)
            elif side == 2:
                px, py, ln, outward = cx-w/2, cy, d, (-1,0)
            else:
                px, py, ln, outward = cx+w/2, cy, d, (1,0)
            gz = z + 1.9
            gh = 1.85
            off = 0.08
            gmat = 'glass_lit' if R.random() < 0.12 else 'glass'
            if outward[1]:
                add_quad(gmat, [(px-ln/2+0.5, py+outward[1]*off, gz-gh/2),
                                (px+ln/2-0.5, py+outward[1]*off, gz-gh/2),
                                (px+ln/2-0.5, py+outward[1]*off, gz+gh/2),
                                (px-ln/2+0.5, py+outward[1]*off, gz+gh/2)])
            else:
                add_quad(gmat, [(px+outward[0]*off, py-ln/2+0.5, gz-gh/2),
                                (px+outward[0]*off, py+ln/2-0.5, gz-gh/2),
                                (px+outward[0]*off, py+ln/2-0.5, gz+gh/2),
                                (px+outward[0]*off, py-ln/2+0.5, gz+gh/2)])
            # mullions
            n_mull = max(2, int(ln//3.5))
            for m in range(1, n_mull):
                t = -ln/2 + m*ln/n_mull
                if outward[1]:
                    box('frame', px+t, py+outward[1]*0.12, gz, 0.09, 0.09, gh)
                else:
                    box('frame', px+outward[0]*0.12, py+t, gz, 0.09, 0.09, gh)
    # ground floor storefront
    for side in range(4):
        if side==0: px,py,ln,o = cx,cy-d/2,w,(0,-1)
        elif side==1: px,py,ln,o = cx,cy+d/2,w,(0,1)
        elif side==2: px,py,ln,o = cx-w/2,cy,d,(-1,0)
        else: px,py,ln,o = cx+w/2,cy,d,(1,0)
        if o[1]:
            add_quad('glass', [(px-ln/2+0.6,py+o[1]*0.1,0.4),(px+ln/2-0.6,py+o[1]*0.1,0.4),
                               (px+ln/2-0.6,py+o[1]*0.1,2.7),(px-ln/2+0.6,py+o[1]*0.1,2.7)])
            box('sign' if R.random()<.5 else 'sign2', px, py+o[1]*0.25, 2.95, ln*0.7, 0.18, 0.7)
            box('frame', px, py+o[1]*0.7, 3.1, ln*0.75, 1.2, 0.08)
        else:
            add_quad('glass', [(px+o[0]*0.1,py-ln/2+0.6,0.4),(px+o[0]*0.1,py+ln/2-0.6,0.4),
                               (px+o[0]*0.1,py+ln/2-0.6,2.7),(px+o[0]*0.1,py-ln/2+0.6,2.7)])
            box('sign2' if R.random()<.5 else 'sign', px+o[0]*0.25, py, 2.95, 0.18, ln*0.7, 0.7)
            box('frame', px+o[0]*0.7, py, 3.1, 1.2, ln*0.75, 0.08)
    # balconies on residential styles
    if style % 3 == 1 and not tower:
        for fl in range(2, floors, 2):
            z = fl*3.3+0.2
            box('concrete', cx, cy-d/2-0.9, z, w-1, 1.8, 0.18)
            box('frame', cx, cy-d/2-1.8, z+0.5, w-1, 0.08, 1.0)
    # roof detail
    for _ in range(3 if not tower else 6):
        rx = cx + R.uniform(-w/3,w/3); ry = cy + R.uniform(-d/3,d/3)
        box('metal', rx, ry, h+1.0, R.uniform(1.5,3), R.uniform(1.5,3), 1.6)
    cylinder('metal', cx+w/4, cy+d/4, h+0.4, 1.3, 2.2, 10)
    if tower or floors > 10:
        box('frame', cx, cy, h+6, 0.2,0.2,12)

blocks = []
for i, x0 in enumerate([-477,-227,23,273]):
    for j, y0 in enumerate([-477,-227,23,273]):
        x1 = x0 + 204 if i<3 else 230
        y1 = y0 + 204 if j<3 else 230
        blocks.append((x0+8,y0+8,x1-8,y1-8))

for bi,(x0,y0,x1,y1) in enumerate(blocks):
    nx = R.choice((2,3)); ny = R.choice((2,3))
    for a in range(nx):
        for b in range(ny):
            lw = (x1-x0)/nx; ld = (y1-y0)/ny
            cx = x0 + lw*(a+0.5) + R.uniform(-2,2)
            cy = y0 + ld*(b+0.5) + R.uniform(-2,2)
            w = lw - R.uniform(8,16); d = ld - R.uniform(8,16)
            if w<12 or d<12: continue
            if R.random() < 0.08:
                # park lot
                box('grass', cx, cy, 0.13, w, d, 0.26)
                for _ in range(10):
                    tx = cx + R.uniform(-w/2+3,w/2-3); ty = cy + R.uniform(-d/2+3,d/2-3)
                    cylinder('trunk', tx,ty,0.2,0.28,2.6,6)
                    cylinder('leaf', tx,ty,2.4,R.uniform(2,3.2),5.5,7)
                continue
            dist_to_water = abs(cy + 565)
            base = 12 if dist_to_water < 250 else 6
            floors = max(2, int(R.gauss(base, 4)))
            floors = min(floors, 26 if R.random()<0.12 else 16)
            style = (bi + a + b) % 3
            building(cx, cy, w, d, floors, style, R.random()<0.1)

# ---------------- vehicles ----------------
for xi,x in enumerate(V_ROADS):
    for k in range(24):
        y = R.uniform(-560,540)
        color = 'car%d' % R.randrange(len(CAR_COLORS))
        if R.random()<0.12:
            box(color, x+R.uniform(-6,6), y, 1.4, 2.6, 6.2, 2.4, math.pi/2)
            box('glass', x+R.uniform(-6,6), y-0.4, 2.6, 2.4, 3.0, 1.0, math.pi/2)
        else:
            yaw = math.pi/2 if R.random()<.5 else 0
            box(color, x+R.uniform(-6,6), y, 0.95, 2.0 if yaw else 4.4, 4.4 if yaw else 2.0, 1.5, yaw)
            box('glass', x+R.uniform(-6,6), y, 1.85, 1.7 if yaw else 2.6, 2.6 if yaw else 1.7, 1.0, yaw)
for y in H_ROADS:
    for k in range(20):
        x = R.uniform(-560,560)
        color = 'car%d' % R.randrange(len(CAR_COLORS))
        box(color, x, y+R.uniform(-6,6), 0.95, 4.4, 2.0, 1.5, 0)
        box('glass', x, y+R.uniform(-6,6), 1.85, 2.6, 1.7, 1.0, 0)

# ---------------- trees, lights, furniture ----------------
for x in V_ROADS:
    for y in range(-540, 540, 26):
        for s in (-1,1):
            if R.random()>0.55: continue
            tx = x + s*(30 if x in MAIN_V else 19)
            cylinder('trunk', tx,y,0.2,0.3,2.8,6)
            cylinder('leaf' if R.random()<.5 else 'leaf2', tx,y,2.5,R.uniform(2.2,3.4),6.0,7)
for y in range(-545, 540, 48):
    for x in range(-540,540,48):
        if R.random()>0.25: continue
        cylinder('trunk',x,y,0.2,0.22,2.2,6)
        cylinder('leaf2',x,y,2.0,R.uniform(1.6,2.6),4.6,7)
for x in V_ROADS:
    for y in range(-520,520,72):
        box('frame', x+15, y, 4.5, 0.16,0.16,9)
        box('lamp', x+15, y, 9.0, 0.9,0.4,0.16)
for y in H_ROADS:
    for x in range(-520,520,90):
        box('frame', x, y+15, 4.5, 0.16,0.16,9)
        box('lamp', x, y+15, 9.0, 0.4,0.9,0.16)
for x in V_ROADS:
    for y in H_ROADS:
        if x in MAIN_V and y in MAIN_H:
            box('frame', x+12, y+12, 3.2, 0.2,0.2,6.4)
            box('sign', x+12, y+12, 6.2, 0.3,1.2,1.6)
for x in range(-560,560,45):
    box('frame', x, -570, 0.7, 0.12,0.12,1.4)
    box('trunk', x, -570, 1.1, 1.2,1.2,0.5)

# ---------------- build meshes ----------------
def generate_uv(obj, scale):
    mesh=obj.data
    uv=mesh.uv_layers.get('UVMap') or mesh.uv_layers.new(name='UVMap')
    for poly in mesh.polygons:
        nx,ny,nz=poly.normal
        for li in poly.loop_indices:
            v=mesh.vertices[mesh.loops[li].vertex_index].co
            if abs(nz)>0.7: uv.data[li].uv=(v.x/scale,v.y/scale)
            elif abs(nx)>abs(ny): uv.data[li].uv=(v.y/scale,v.z/scale)
            else: uv.data[li].uv=(v.x/scale,v.z/scale)

col = bpy.data.collections.new('CITY_DISTRICT')
sc.collection.children.link(col)
for key,(v,f) in BUCK.items():
    if not v: continue
    if key.startswith('car'):
        mat = CAR_COLORS[int(key[3:])]
        scale = 5.0
    else:
        mat = MAT[key]
        scale = 6.0 if 'wall' in key else 8.0
    m=bpy.data.meshes.new('CITY_'+key.upper())
    m.from_pydata(v,[],f); m.update(); m.materials.append(mat)
    o=bpy.data.objects.new('CITY_'+key.upper(),m)
    col.objects.link(o)
    generate_uv(o,scale)

# ---------------- lighting & renders ----------------
sun_d=bpy.data.lights.new('SUN','SUN'); sun_d.energy=1.6
sun=bpy.data.objects.new('SUN',sun_d); sc.collection.objects.link(sun)
sun.rotation_euler=(math.radians(48),math.radians(-28),math.radians(20))
world=bpy.data.worlds.new('W'); world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(0.32,0.40,0.52,1)
bg.inputs['Strength'].default_value=0.7
sc.world=world
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=12
sc.render.resolution_x=1100; sc.render.resolution_y=700
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'

def render(name,loc,tgt,lens):
    cd=bpy.data.cameras.new(name); cam=bpy.data.objects.new(name,cd)
    sc.collection.objects.link(cam)
    cam.location=loc; cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    cd.clip_end=10000; cd.lens=lens; sc.camera=cam
    fp=os.path.join(PREV,name+'.png'); sc.render.filepath=fp
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam,do_unlink=True); bpy.data.cameras.remove(cd)
    return os.path.getsize(fp)

views={
 'aerial':render('01_aerial',(-350,-750,620),(0,-50,30),30),
 'waterfront':render('02_waterfront',(-150,-830,35),(0,-300,45),28),
 'street':render('03_street',(0,-430,2),(-250,-430,3),26),
}
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.gltf(filepath=GLB,export_format='GLB',use_selection=False,export_yup=True)
result={'blend':BLEND,'glb':GLB,'glb_bytes':os.path.getsize(GLB),
        'objects':len(sc.objects),'views':views,
        'pbr_sets':sorted(set(k.split('_')[0] for k in os.listdir(PBR)))}
