"""Run with Blender 5.1 in background mode. Writes Luna.blend in the current folder."""
import bpy as b, math, random, os, bmesh
if not b.app.background:
    raise RuntimeError("Run in background mode only to protect the open scene.")
if os.path.exists("Luna.blend"):
    raise FileExistsError("Build in an empty folder to preserve Luna.blend.")
from mathutils import Vector
from math import pi,cos,sin
random.seed(37)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=24
s.view_settings.exposure=-.92
s.cycles.use_denoising=True
s.cycles.max_bounces=5
s.cycles.sample_clamp_indirect=3
s.render.resolution_x,s.render.resolution_y=720,1280
s.render.fps=24
s.frame_end=120
s.render.image_settings.file_format='PNG'
s.render.filepath='//frames/'
s.view_settings.look='AgX - Medium High Contrast'
s.world=b.data.worlds.new('Blue hour')
s.world.color=(.009,.022,.07)
def material(name,c,r=.35,m=0,e=0):
    a=b.data.materials.new(name)
    a.diffuse_color=(*c,1)
    a.use_nodes=True
    bs=a.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',(*c,1)),('Metallic',m),('Roughness',r),('Emission Color',(*c,1)),('Emission Strength',e)]:
        bs.inputs[k].default_value=v
    return a
def group(name):
    global col
    col=b.data.collections.new(name)
    s.collection.children.link(col)
def obj(name,data,pos):
    a=b.data.objects.new(name,data)
    col.objects.link(a)
    a.location=pos
    return a
cache={}
def primitive(name,p,d,mat,bev=0,n=0,rot=(0,0,0)):
    k=(d,mat,bev,n)
    if k not in cache:
        mesh=b.data.meshes.new(name)
        bm=bmesh.new()
        if n:bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=d[0],radius2=d[0],depth=d[2])
        else:
            bmesh.ops.create_cube(bm,size=1)
            bmesh.ops.scale(bm,vec=d,verts=bm.verts[:])
        if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=3,affect='EDGES')
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat)
        cache[k]=mesh
    a=obj(name,cache[k],p)
    a.rotation_euler=rot
    return a
def box(p,d,m,bv=0):return primitive(m.name,p,d,m,bv)
X=(0,pi/2,0)
Y=(pi/2,0,0)
def disc(p,r,h,m,rot=X,n=64,bv=.002):return primitive(m.name,p,(r,r,h),m,bv,n,rot)
def line(points,r,mat,loop=False):
    c=b.data.curves.new('Tube','CURVE')
    c.dimensions='3D'
    c.bevel_depth=r
    c.bevel_resolution=3
    path=c.splines.new('POLY')
    path.points.add(len(points)-1)
    for v,p in zip(path.points,points):v.co=(*p,1)
    path.use_cyclic_u=loop
    c.materials.append(mat)
    return obj(mat.name,c,(0,0,0))
def text(st,p,size,mat,angle=0):
    c=b.data.curves.new(st,'FONT')
    c.body=st
    c.align_x='CENTER'
    c.align_y='CENTER'
    c.size=size
    c.extrude=.001
    c.materials.append(mat)
    a=obj(st,c,p)
    a.rotation_euler=(pi/2,0,angle)
    return a
def light(p,target,w,color,width,height):
    a=b.data.lights.new('Softbox','AREA')
    a.energy=w
    a.color=color
    a.shape='RECTANGLE'
    a.size=width
    a.size_y=height
    t=obj('Softbox',a,p)
    t.rotation_euler=(Vector(target)-t.location).to_track_quat('-Z','Y').to_euler()
black=material('Graphite',(.012,.019,.033),.35,.35)
rubber=material('Rubber',(.007,.011,.022),.53)
steel=material('Brushed steel',(.39,.45,.49),.29,.78)
chrome=material('Door trim',(.61,.69,.74),.165,.93)
enamel=material('Seafoam enamel',(.43,.62,.62),.26,.32)
glass=material('Tinted glass',(.018,.045,.068),.115,.5)
tile=material('Ceramic',(.055,.17,.21),.2,.22)
pale=material('Pale ceramic',(.22,.34,.36),.21,.14)
teal=material('Teal',(.019,.12,.14))
wall=material('Plaster',(.15,.25,.29),.68)
amber=material('Mustard vinyl',(.94,.35,.04),.33)
red=material('Coral lacquer',(.65,.035,.021),.23,.24)
ice=material('Fluorescent',(.44,.92,1),.3,0,5)
hot=material('Neon rose',(1,.025,.106),.25,0,9)
warm=material('Tungsten',(1,.43,.12),.29,0,4)
led=material('LED',(.013,1,.65),.2,0,3)
group('01  /  Ceramic and architecture')
box((0,.4,-.065),(5,12,.09),black)
for j in range(23):
    for i in range(10):
        box(((i-4.5)*.5,(j-10)*.5,-.025),(.497,.497,.05),pale if (i+j)%2 else tile,.004)
for side in (-1,1):
    box((side*2.35,.5,1.65),(.1,11,3.3),wall)
    box((side*2.28,.5,.13),(.08,11,.26),black)
    for z,h,m in [(2.48,.19,teal),(2.64,.04,amber),(2.72,.02,enamel)]:
        box((side*2.29,.5,z),(.04,11,h),m)
box((0,0,3.34),(5,12,.1),wall)
for x in (-1.87,1.87,-1.77,1.77):disc((x,0,3.13),.035,11,steel,Y,24)
for y in (-3,-.15,2.55,4.65):
    for x in (-.89,.89):disc((x,y,3.14),.009,.32,black,(0,0,0),12)
    box((0,y,2.985),(2.12,.31,.088),black,.02)
    for k in (-.08,.08):box((0,y+k,2.93),(2,.052,.042),ice,.018)
    light((0,y,2.9),(0,y,0),54,(.29,.78,1),2,.32)
group('02  /  Double stack washers')
for j in range(9):
    y=-2.77+j*.91
    box((1.79,y,1.19),(1,.896,2.34),steel,.028)
    box((1.28,y,1.19),(.048,.891,2.28),enamel,.012)
    box((1.26,y,.095),(.09,.89,.17),black,.006)
    for k in range(2):
        z=.62+k*1.076
        for x,r,h,m in [(1.245,.388,.049,black),(1.209,.368,.067,chrome),(1.172,.318,.042,rubber),(1.147,.283,.024,steel),(1.13,.258,.018,glass)]:
            disc((x,y,z),r,h,m,X,96,.008)
        line([(1.115,y+.234*cos(t*.08),z+.234*sin(t*.08)) for t in range(79)],.004,chrome,True)
        box((1.116,y+.311,z),(.066,.05,.167),black,.018)
        box((1.248,y,z+.469),(.05,.83,.134),black,.008)
        disc((1.195,y-.32,z+.47),.045,.06,chrome,X,32)
        text('%02d'%(j*2+k+1),(1.216,y+.317,z+.47),.08,enamel,-pi/2)
        text('0:%02d'%random.randint(11,54),(1.218,y+.04,z+.47),.058,led if j%3 else warm,-pi/2)
        for t in range(3):disc((1.215,y-.159-t*.036,z+.471),.009,.02,hot if t==0 else steel,X,12)
    for t in range(6):box((1.198,y,2.26+t*.014),(.02,.55,.006),rubber)
box((1.75,.8,2.4),(1.22,8.25,.095),black,.015)
box((1.146,.8,2.43),(.03,8.22,.016),ice)
group('03  /  Waiting area')
for y in (-2.5,-1.84,-1.18,-.52,.14,.8,1.46):
    box((-1.827,y,.49),(.63,.615,.118),amber,.056)
    box((-2.097,y,.762),(.118,.615,.65),amber,.056).rotation_euler[1]=-.17
    for x in (-2,-1.61):disc((x,y,.213),.026,.44,chrome,(0,0,0),16)
    box((-1.84,y,.39),(.61,.08,.1),black,.016)
for y in (-1.6,.24,1.55):
    box((-2.265,y,1.88),(.065,1.04,1.28),black,.016)
    box((-2.22,y,1.88),(.035,.978,1.22),teal)
    for t in range(4):disc((-2.194+t*.004,y,1.99),.399-t*.086,.005,[amber,red,amber,teal][t],X)
    text('L U N A',(-2.182,y,1.49),.137,enamel,pi/2)
group('04  /  Vending machine')
box((-1.74,2.83,1.125),(1.054,1.5,2.25),red,.075)
box((-1.75,2.063,1.7),(.894,.04,.56),warm,.016)
text('SODA',(-1.75,2.03,1.7),.258,red)
box((-1.196,2.83,1.32),(.05,1.24,1.47),black,.019)
for k in range(4):
    z=.8+k*.334
    box((-1.153,2.84,z-.146),(.102,1.18,.028),steel,.009)
    box((-1.124,2.84,z-.12),(.029,1.17,.017),warm)
    for j in range(7):
        y=2.36+.158*j
        disc((-1.145,y,z),.059,.214,[red,amber,teal,enamel][(j+k)%4],(0,0,0),24)
        disc((-1.145,y,z+.099),.059,.012,chrome,(0,0,0),24)
        disc((-1.086,y,z),.033,.005,enamel,X,16)
box((-1.19,2.83,.372),(.068,.88,.232),black,.03)
light((-1,2.64,1.3),(.7,1.8,.24),110,(1,.25,.065),1,1.49)
light((-1.58,2,1.74),(-.78,-1,.3),75,(1,.22,.05),.8,.55)
group('05  /  Storefront and skyline')
night=material('Cobalt',(.013,.083,.41),.62,0,1.2)
box((0,12,4),(22,.1,18),night)
for j in range(13):
    x=-7+j*1.14
    h=random.uniform(1.7,4.9)
    box((x,9,h/2),(1.11,1,h),black)
    for r in range(int(h/.34)):
        for i in range(3):
            if random.random()<.52:box((x+(i-1)*.29,8.49,.2+r*.34),(.15,.02,.14),random.choice((warm,night,night,ice)))
for x in (-2.26,-1.16,1.16,2.26):
    box((x,5.12,1.6),(.077,.14,3.2),black)
for z,h in [(.16,.32),(2.66,.09),(3.06,.5)]:
    box((0,5.12,z),(4.6,.18,h),black)
for x in (-.045,.045):
    box((x,5.12,.69),(.045,.12,1.38),steel)
    box((x*3,4.98,.99),(.034,.038,.43),chrome,.009)
box((0,5.1,1.404),(2.33,.1,.044),steel)
light((0,5,1.74),(0,.3,.3),295,(.095,.3,1),4.2,2.7)
group('06  /  Luna neon')
box((0,4.94,2.052),(2.21,.084,1.057),black,.04)
for x in (-.964,.964):
    disc((x,4.95,2.9),.009,.75,steel,(0,0,0),12)
text('L U N A',(0,4.881,2.179),.488,hot)
text('2 4   H   /   L A U N D R Y',(0,4.88,1.795),.134,ice)
line([(-.93,4.87,1.948),(.93,4.87,1.948)],.006,hot)
light((0,4.8,2.09),(.16,.14,.2),115,(1,.017,.117),2,.72)
light((-2.04,.19,1.78),(.98,-.47,.76),100,(1,.07,.055),1.1,.76)
group('07  /  Wire trolley')
cx,cy=-.76,.66
for side in (-1,1):
    for end in (-1,1):
        x,y=cx+.245*side,cy+.33*end
        disc((x,y,.078),.075,.052,rubber)
        disc((x,y,.078),.038,.067,chrome)
        line([(x,y,.08),(x,y,.235),(x,y-.11*end,.44)],.019,chrome)
for z,r,m in [(.235,.024,chrome),(.44,.022,chrome),(.57,.007,steel),(.71,.007,steel),(.83,.023,red)]:
    w=.24+.085*(z-.44)
    h=.33+.13*(z-.44)
    line([(cx+a*w,cy+b*h,z) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],r,m,True)
for side in (-1,1):
    for j in range(-6,7):
        line([(cx+.24*side,cy+j*.055,.44),(cx+.273*side,cy+j*.063,.83)],.005,chrome)
    for j in range(-4,5):
        line([(cx+j*.06,cy+side*.33,.44),(cx+j*.068,cy+side*.38,.83)],.005,chrome)
for j in range(-4,5):
    line([(cx+j*.06,cy-.33,.44),(cx+j*.06,cy+.33,.44)],.006,steel)
line([(cx-.24,cy-.33,.44),(cx-.28,cy-.45,.99),(cx+.28,cy-.45,.99),(cx+.24,cy-.33,.44)],.014,chrome)
disc((cx,cy-.45,.99),.025,.5,red)
for i,m in enumerate((teal,amber,enamel)):
    box((cx,cy,.514+.105*i),(.429,.57,.125),m,.059).rotation_euler[2]=.12*i
group('08  /  Dolly')
cam=obj('Aisle',b.data.cameras.new('Aisle'),(0,0,0))
s.camera=cam
cam.data.lens=21
cam.data.sensor_fit='VERTICAL'
cam.data.sensor_height=34
for f,x,y in [(1,.39,-4.07),(120,-.03,-2.52)]:
    cam.location=(x,y,1.18)
    cam.rotation_euler=(Vector((0,4.9,1.23))-cam.location).to_track_quat('-Z','Y').to_euler()
    for key in ('location','rotation_euler'):cam.keyframe_insert(data_path=key,frame=f)
s.frame_set(1)
for index,title in [(1,'Entry'),(60,'Aisle'),(120,'Luna')]:
    s.timeline_markers.new(title,frame=index)
for screen in b.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.region_3d.view_perspective='CAMERA'
            view.region_3d.view_camera_zoom=-6
            view.overlay.show_overlays=False
            view.shading.color_type='MATERIAL'
            view.shading.show_cavity=True
s.render.use_persistent_data=True
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Luna.blend'),compress=True)
