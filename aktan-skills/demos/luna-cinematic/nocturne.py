"""Run on a disposable copy of the original LUNA, from Blender or Blender MCP."""
import bpy as b, bmesh, random, math, os
from mathutils import Vector
from math import pi,sin,cos
from pathlib import Path
s=b.context.scene
assert s.camera.name=="Aisle" and len(s.objects)==1089, "Start with a fresh copy of Luna.blend"
dest=Path(b.data.filepath).with_name("Luna-Nocturne.blend")
assert not dest.exists(), "Use a fresh folder"
random.seed(337)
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

steel,chrome,rubber,graph,glass,amber,enamel,red,ice,warm,hot,led,teal=[b.data.materials[k] for k in ('Brushed steel','Door trim','Rubber','Graphite','Tinted glass','Mustard vinyl','Seafoam enamel','Coral lacquer','Fluorescent','Tungsten','Neon rose','LED','Teal')]
def shader(m):return m.node_tree.nodes.get("Principled BSDF")
def tint(m,c,power=0):
    m.diffuse_color=(*c,1)
    shader(m).inputs['Base Color'].default_value=(*c,1)
    shader(m).inputs['Emission Color'].default_value=(*c,1)
    shader(m).inputs['Emission Strength'].default_value=power
def grain(m,scale,lo,hi,strength,distance):
    g=m.node_tree
    def node(k,x,y):
        a=g.nodes.new('ShaderNode'+k)
        a.location=(x,y)
        return a
    pos=node('NewGeometry',-1100,220)
    noise=node('TexNoise',-880,220)
    noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=4
    noise.inputs['Roughness'].default_value=.68
    g.links.new(pos.outputs['Position'],noise.inputs['Vector'])
    ramp=node('ValToRGB',-620,250)
    for e,t,c in zip(ramp.color_ramp.elements,(.27,.72),(lo,hi)):
        e.position=t
        e.color=(c,c,c,1)
    g.links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
    g.links.new(ramp.outputs['Color'],shader(m).inputs['Roughness'])
    bump=node('Bump',-330,-200)
    bump.inputs['Strength'].default_value=strength
    bump.inputs['Distance'].default_value=distance
    g.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    g.links.new(bump.outputs[0],shader(m).inputs['Normal'])
for k,c in [('Ceramic',(.022,.044,.049)),('Pale ceramic',(.087,.116,.12))]:
    m=b.data.materials[k]
    tint(m,c)
    grain(m,3.85,.085,.34,.24,.0028)
    shader(m).inputs['Coat Weight'].default_value=.19
    shader(m).inputs['Coat Roughness'].default_value=.115
grain(steel,148,.15,.35,.15,.00015)
grain(chrome,38,.095,.215,.08,.0002)
grain(enamel,50,.21,.38,.14,.00023)
grain(amber,74,.29,.53,.16,.00029)
grain(red,42,.18,.4,.075,.00022)
grain(b.data.materials['Plaster'],44,.52,.92,.47,.0016)
tint(enamel,(.29,.36,.355))
tint(amber,(.48,.132,.023))
tint(red,(.32,.034,.012))
tint(glass,(.006,.013,.017))
tint(ice,(.41,.91,.84),5.6)
tint(hot,(1,.044,.012),14)
tint(warm,(1,.5,.191),6)
tint(led,(.04,.9,.69),4)
tint(b.data.materials['Plaster'],(.048,.071,.072))
s.view_settings.exposure=-1.18
s.view_settings.look='AgX - Medium High Contrast'
s.cycles.sample_clamp_indirect=4
s.cycles.samples=24
s.render.resolution_x,s.render.resolution_y=1080,1920
s.render.resolution_percentage=100
s.render.use_motion_blur=True
s.render.motion_blur_shutter=.45
s.render.fps=24
s.render.filepath='//frames/'
group('09  /  Detail lights')
for i,(power,c) in enumerate([(9,(.46,.72,.73)),(24,(.43,.85,.77)),(16,(.36,.69,.65)),(11,(.5,.79,.85)),(95,(1,.367,.098)),(76,(1,.276,.048)),(227,(.096,.39,.64)),(88,(1,.069,.014)),(8,(1,.38,.145))]):
    l=b.data.lights['Softbox'+('.%03d'%i if i else '')]
    l.energy=power
    l.color=c
light((1.02,.2,2.364),(.62,.18,.1),18,(.4,.92,1),.06,5.3)
light((-.84,-1.9,2.34),(-1.6,.9,.2),20,(.86,.32,.087),.08,1.4)
light((1.06,3.41,1.6),(-.81,.71,.33),38,(.11,.42,.78),.3,1.4)
# A passing vehicle sweeps a warm reflection across the floor.
light((0,4.73,.74),(0,-1.2,.05),15,(1,.48,.19),.38,.16)
lamp=col.objects[-1]
for key,xx,energy in [(1,-2,0),(30,-1.8,0),(51,-.83,34),(67,.2,46),(83,1.7,0),(120,2,0)]:
    lamp.location.x=xx
    lamp.keyframe_insert(data_path='location',frame=key)
    lamp.data.energy=energy
    lamp.data.keyframe_insert(data_path='energy',frame=key)
group('10  /  Architecture')
paint=material('Satin pewter',(.123,.148,.14),.34,.52)
brass=material('Champagne',(.42,.22,.08),.24,.72)
milk=material('Screenprint',(.74,.76,.67),.38)
dim=material('Standby',(.062,.102,.092),.49,.19)
orange=material('Amber indicator',(1,.175,.024),.3,0,5)
for x in [-2.19,-1.09,0,1.09,2.19]:
    box((x,.48,3.279),(.025,10.8,.022),paint,.003)
for j in range(13):
    y=-4.4+j*.84
    box((0,y,3.277),(4.57,.024,.024),paint,.003)
for y in [-1.48,1.65,4.18]:
    box((.43,y,3.256),(.59,.44,.028),graph,.013)
    for i in range(13):box((.43,y+(i-6)*.031,3.23),(.56,.014,.025),paint,.004)
for y in [-3,-.15,2.55,4.65]:
    for x in [-.986,.986]:
        box((x,y,2.932),(.045,.28,.056),paint,.008)
    for x in [-.86,-.43,0,.43,.86]:
        box((x,y,2.898),(.009,.3,.014),steel,.003)
for x in [-2.19,-2.095]:
    disc((x,0,2.95),.031,10,paint,Y)
    for j in range(-3,5):disc((x,j,2.95),.042,.066,brass,Y)
# Replace perfect black discs with convex, smoky portholes.
group('11  /  Instrument panels')
def ellipse(p,sc,m,sub=2):
    k=('ball',m,sub)
    if k not in cache:
        bm=bmesh.new()
        bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
        mesh=b.data.meshes.new(m.name)
        bm.to_mesh(mesh)
        bm.free()
        for poly in mesh.polygons:poly.use_smooth=True
        mesh.materials.append(m)
        cache[k]=mesh
    a=obj(m.name,cache[k],p)
    a.scale=sc
    return a
shader(glass).inputs['Coat Weight'].default_value=.85
shader(glass).inputs['Coat Roughness'].default_value=.062
grain(glass,8,.07,.17,.1,.00051)
for j in range(9):
    y=-2.77+j*.91
    for k in range(2):
        z=.62+k*1.076
        ellipse((1.13,y,z),(.068,.241,.241),glass,4)
        for h in (0,.008):
            line([(1.17-h,y+(.356-h)*cos(t*pi/48),z+(.356-h)*sin(t*pi/48)) for t in range(96)],.003,steel,True)
        box((1.119,y-.333,z),(.048,.044,.134),steel,.011)
        for off in [-.046,.046]:disc((1.091,y-.332,z+off),.009,.009,graph,X,12)
        for off in [-.26,-.2,.143,.206]:
            disc((1.215,y+off,z+.466),.015,.02,paint,X,16)
        box((1.123,y+.303,z),(.033,.06,.146),steel,.011)
        text('CYCLE',(1.215,y-.219,z+.505),.017,milk,-pi/2)
        text('L U N A',(1.207,y+.28,z+.345),.037,graph,-pi/2)
        for q in range(3):box((1.251,y+.288,z+.298-q*.012),(.005,.104-q*.009,.004),graph)
    for q in range(7):
        box((1.209,y,.051+.012*q),(.011,.72,.004),steel)
group('12  /  Street after rain')
# Fine street lights at several distances instead of flat white squares.
for a in b.data.collections['05  /  Storefront and skyline'].objects:
    if a.location.y>7 and a.type=='MESH':
        if a.location.y<8.6:a.hide_render=True
        elif a.location.y<10:a.location.y+=2.2
tint(b.data.materials['Cobalt'],(.013,.068,.12),.65)
asphalt=material('Rain on pavement',(.009,.018,.025),.16)
grain(asphalt,11,.065,.3,.25,.003)
box((0,8,-.065),(18,6,.08),asphalt)
street=[material('Street gold',(1,.42,.092),.3,0,8),material('Diner blue',(.018,.45,.66),.27,0,8),material('Tail lamp',(1,.015,.002),.2,0,8)]
for i in range(55):
    x=random.uniform(-5.5,5.5)
    p=random.uniform(7.6,10.4)
    z=random.choice([.32,.55,1.3,1.95,2.35,3.45])+random.uniform(-.18,.18)
    r=random.uniform(.011,.037)
    ellipse((x,p,z),(r,r,r),random.choice(street))
for i in [-3.4,-1.44,1.8,3.37]:
    disc((i,8.49,1.7),.052,3.4,graph,(0,0,0))
    box((i,8.49,2.32),(.065,.17,.84),random.choice(street),.028)
for i in [-2.14,-1.23,1.22,2.14]:
    box((i,5.034,1.51),(.024,.026,2.28),brass,.004)
for x in (-.97,.97):
    box((x,5.029,.247),(.39,.041,.129),steel,.005)
    box((x,5.029,1.06),(.034,.023,1.43),steel,.005)
for x in (-.135,.135):
    for h in (.785,1.202):disc((x,5.023,h),.018,.092,steel,Y,20)
    text('PULL',(x,4.951,1.311),.048,milk)
for k in range(240):
    x=random.uniform(-1.84,1.84)
    z=random.uniform(.35,1.5)
    r=random.uniform(.001,.0065)
    ellipse((x,5.11,z),(r,r*.64,r*random.uniform(1,4)),chrome,1)
group('13  /  Hand-bent neon')
# Open counterforms, doubled tubes and metal standoffs.
for a in b.data.collections['06  /  Luna neon'].objects:
    if a.type=='FONT' and 'L U N A' in a.data.body:a.hide_render=True;a.hide_viewport=True
tube=material('Blush neon',(1,.075,.024),.2,0,17)
u=[(-.39,.16),(-.39,-.031)]+[(-.258+.132*cos(t*pi/28),-.031+.132*sin(t*pi/28)) for t in range(28,57)]+[(-.126,.16)]
for path in [[(-.81,.16),(-.81,-.15),(-.579,-.15)],u,[(.079,-.157),(.079,.15),(.343,-.15),(.343,.157)],[(.533,-.16),(.68,.15),(.827,-.16)],[(.595,-.047),(.765,-.047)]]:
    line([(x,4.851,z+2.18) for x,z in path],.0125,tube)
    for x,z in (path[0],path[-1]):disc((x,4.885,z+2.18),.017,.061,brass,Y,16)
for h in (1.55,2.56):box((0,4.88,h),(2.21,.041,.021),brass,.004)
light((0,4.821,2.175),(0,5.1,2.15),6,(1,.035,.01),1.67,.225)
group('14  /  Vending and textiles')
for i in range(4):
    for j in range(7):
        y=2.36+.158*j
        z=.8+i*.334
        text('O',( -1.08,y,z),.063,red,pi/2)
        disc((-1.145,y,z-.101),.059,.009,steel,(0,0,0),24)
for x in (-2.192,-1.308):
    box((x,2.036,1.7),(.026,.022,.559),steel,.004)
box((-1.72,2.041,.95),(.6,.046,.224),graph,.012)
text('ICE   COLD',(-1.72,2.009,.95),.084,milk)
box((-1.72,2.04,.38),(.55,.09,.25),rubber,.032)
box((-1.72,1.987,.396),(.512,.021,.163),paint,.018)
box((-1.72,2.028,1.234),(.34,.04,.102),graph,.009)
for i in range(4):disc((-1.829+i*.07,1.994,1.233),.018,.02,orange if i==1 else steel,Y,24)
for x in (-1.32,-2.149):
    for i in range(6):box((x,2.043,.292+i*.024),(.109,.032,.012),graph)
# Folded terry, with rolled lips and visible hems.
for a in b.data.collections['07  /  Wire trolley'].objects:
    if .4<a.dimensions.x<.46 and a.type=='MESH' and a.dimensions.z>.1:
        m=material('Woven cotton',random.choice([(.15,.24,.223),(.48,.355,.173),(.5,.51,.43)]),.84)
        grain(m,325,.65,.98,.7,.0017)
        shader(m).inputs['Sheen Weight'].default_value=.35
        a.data.materials[0]=m
        for z in [-.025,.02]:
            roll=box((0,0,0),(.394,.052,.05),m,.019)
            roll.parent=a
            roll.location=(0,-.271,z)
# Long-lens character in a narrow room.
cam=s.camera
cam.animation_data_clear()
cam.data.lens=23.5
cam.data.dof.use_dof=True
cam.data.dof.aperture_fstop=2.1
cam.data.dof.aperture_blades=9
cam.data.dof.aperture_ratio=1.18
for f,x,y,z,focus in [(1,.493,-4.48,1.086,4.5),(60,.266,-3.58,1.134,5.8),(120,-.029,-2.66,1.207,7.47)]:
    cam.location=(x,y,z)
    cam.rotation_euler=(Vector((-.08,4.9,1.233))-cam.location).to_track_quat('-Z','Y').to_euler()
    for key in ('location','rotation_euler'):cam.keyframe_insert(data_path=key,frame=f)
    cam.data.dof.focus_distance=focus
    cam.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
s.frame_set(1)
s.render.use_persistent_data=True
print("Scene ready",len(s.objects),dest)

assert len(s.objects)==1971 and s.camera.name=='Aisle'
random.seed(22)
def shader(m):return m.node_tree.nodes.get("Principled BSDF")
for m in ('Ceramic','Pale ceramic'):
    shader(b.data.materials[m]).inputs['Coat Roughness'].default_value=.155
    b.data.materials[m].node_tree.nodes.get('Bump').inputs['Strength'].default_value=.124
group('15  /  Opposite storefronts')
ink=material('Night brick',(.003,.012,.022),.51,0,.23)
steel=b.data.materials['Brushed steel']
cold=material('Blue shop',(.009,.115,.188),.37,0,1.25)
pane=material('Jade glass',(.018,.179,.168),.39,0,1.12)
bulb=material('Bar light',(1,.344,.075),.28,0,3)
for j in range(-5,6):
    x=j*.73
    box((x,8.4,1.26),(.7,.087,2.18),cold if j%4!=2 else pane,.012)
    box((x,8.33,1.82),(.73,.024,.049),ink)
    for k in range(random.randint(2,5)):
        h=random.uniform(.15,.91)
        box((x+random.uniform(-.23,.23),8.15,.14+h/2),(.148,.19,h),ink)
    box((x,8.246,2.29),(.68,.054,.019),bulb if j%3 else pane)
    box((x-.335,8.25,1.26),(.037,.053,2.34),ink)
for j in range(-3,4):
    box((j*1.32,8.16,.24),(1.312,.37,.39),ink)
for j in range(8):
    box((-.97,8,1.43+j*.074),(1.54,.04,.029),ink)
for x in (-2.39,1.94):
    box((x,7.35,1.54),(.095,.16,3.11),ink)
    box((x+.1,7.35,1.54),(.035,.06,1.97),bulb)
for x in (-1.53,1.9):
    light((x,7.09,1.22),(x,5.35,0),22,(.185,.54,.86),.6,1.34)
for a in b.data.collections['12  /  Street after rain'].objects:
    if a.type=='MESH' and a.name.startswith(('Diner blue','Street gold','Tail lamp')) and a.dimensions.x<.081:
        a.location.y=6.78+random.random()*.76
        a.scale*=1.37
for a in b.data.collections['13  /  Hand-bent neon'].objects:
    if a.type=='CURVE': a.data.bevel_depth=.014
# Edge light on the folded towels.
light((-.93,.88,2.51),(-.71,.56,.5),13,(1,.61,.29),.4,.28)
s.frame_set(1)
print("Final",len(s.objects))
b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
