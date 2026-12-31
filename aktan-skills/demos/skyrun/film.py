import sys,os,random,subprocess
sys.path.insert(0,'libs')
import moderngl as gl,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from math import *
W=720 if len(sys.argv)==1 else 360
H=W*16//9
ctx=gl.create_standalone_context()
def vec(*x):return np.array(x,float)
def unit(v):return v/np.linalg.norm(v)
def T(x=0,y=0,z=0,rx=0,ry=0,rz=0):
 a,b,c,d,e,f=cos(rx),sin(rx),cos(ry),sin(ry),cos(rz),sin(rz)
 return np.array([[e*c,e*d*b-f*a,e*d*a+f*b,x],[f*c,f*d*b+e*a,f*d*a-e*b,y],[-d,c*b,c*a,z],[0,0,0,1.]])
def view(eye,target):
 z=unit(vec(*eye)-target);x=unit(np.cross([0,1,0],z));v=np.eye(4);v[:3,:3]=[x,np.cross(z,x),z];v[:3,3]=-v[:3,:3]@eye;return v
def sat(x):return min(1,max(0,x))
def ease(x):
 u=sat(x);return u*u*(3-2*u)
def rgb(n):return [(n>>i&255)/255 for i in (16,8,0)]
items=[]
def box(p,x,y,z,w,h,d,col,g=0,rx=0,ry=0,rz=0):
 m=p@T(x,y,z,rx,ry,rz);m[:3,:3]*=[w,h,d];items.append([*m.T.ravel(),*rgb(col),g])
I=T()
verts=[]
for k in range(3):
 for sign in (-1,1):
  for a,b in [(-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)]:
   verts.append(np.roll([sign,a,b],k)*.5)
vbo=ctx.buffer(np.array(verts,'f').tobytes());inst=ctx.buffer(reserve=20000*80)
vs="""#version 330
in vec3 pos; in mat4 M; in vec4 color;
uniform mat4 vp; out vec3 p;out vec4 col;out vec3 q;
void main(){p=(M*vec4(pos,1)).xyz;q=pos;col=color;gl_Position=vp*vec4(p,1);}
"""
fs="""#version 330
in vec3 p,q;in vec4 col;out vec4 frag;
uniform vec3 eye;uniform float t;uniform mat4 sun;uniform sampler2DShadow sm;
void main(){
vec3 V=normalize(eye-p),N=normalize(cross(dFdx(p),dFdy(p)));if(dot(N,V)<0.)N=-N;
vec3 L=normalize(vec3(-.55,1.,-.45)); vec3 s=(sun*vec4(p,1)).xyz*.5+.5;
float sh=texture(sm,vec3(s.xy,s.z-.0018));
vec3 c=col.rgb*(vec3(.53,.55,.73)+.19*N.y+vec3(.74,.54,.32)*max(dot(N,L),0.)*sh);
c+=vec3(.97,.39,.16)*pow(1.-max(dot(V,N),0.),3.)*.56;
c+=vec3(1.,.18,.02)*max(0.,.4-N.y)*.28;
vec3 ed=smoothstep(vec3(.466),vec3(.5),abs(q)); c+=.095*max(0.,ed.x+ed.y+ed.z-1.);
if(col.w>0.)c=col.rgb*col.w;
if(col.w<0.){
vec2 u=p.xz;float a=sin(u.x*1.1+t+sin(u.y*2.))+sin(u.y*1.7-t+sin(u.x*1.4))+sin(dot(u,vec2(2.,1.3))+t);
c=mix(vec3(.53,.035,.1),vec3(1.55,.27,.015),smoothstep(-2.,2.,a))+vec3(.95,.69,.11)*pow(1.-abs(sin(a*2.+t*.7)),4.);
}
float fog=1.-exp(-.038*max(0.,length(eye-p)-11.));c=mix(c,vec3(.94,.53,.54),fog*.9);
frag=vec4(c,1.);}
"""
def prog(f):return ctx.program(vertex_shader=vs,fragment_shader=f)
pr=prog(fs);dp=prog('#version 330\nvoid main(){}')
def vao(p):return ctx.vertex_array(p,[(vbo,'3f','pos'),(inst,'16f 4f /i','M','color') if p==pr else (inst,'16f 16x /i','M')])
va=vao(pr);vd=vao(dp)
shadow=ctx.depth_texture((1536,1536));shadow.repeat_x=shadow.repeat_y=False
sf=ctx.framebuffer(depth_attachment=shadow)
tex=ctx.texture((W,H),4,dtype='f2');fb=ctx.framebuffer([tex],ctx.depth_renderbuffer((W,H)));out=ctx.simple_framebuffer((W,H))
sky=Image.open('sky.png').convert('RGB').resize((1024,1536));sk=ctx.texture(sky.size,3,sky.tobytes())
post=ctx.program(vertex_shader="""#version 330
out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0,1);}""",fragment_shader="""#version 330
uniform sampler2D img,sky;in vec2 uv;out vec4 frag;uniform float pitch,flash;
void main(){vec4 v=texture(img,uv);vec2 d=1./vec2(textureSize(img,0));vec3 c=v.rgb;
if(v.a<.5)c=mix(texture(sky,vec2(uv.x,clamp(1.-uv.y+pitch,.01,.99))).rgb,vec3(.68,.33,.55),.18);
vec3 bloom=vec3(0);for(int i=0;i<20;i++){float a=float(i)*2.4;vec3 m=texture(img,uv+d*vec2(cos(a),sin(a))*(1.+float(i)*1.3)).rgb;bloom+=m*max(0.,max(m.r,max(m.g,m.b))-.97);}
c+=bloom*.056;c*=1.1-.53*dot(uv-.5,uv-.5);c=(c-.5)*1.08+.5;frag=vec4(c+flash,1);}""")
quad=ctx.vertex_array(post,[])
ink=0x17162b;gold=0xffbc22;red=0xf52531;cyan=0x15edff;white=0xfff5de
def cat(p,t):
 box(p,0,0,0,1.14,.92,.86,0xff9530)
 for i in (-1,1):
  box(p,.38*i,.5,0,.3,.32,.46,0xff9324,rz=-.17*i)
  box(p,.38*i,.52,.242,.15,.17,.03,0xff5276)
  box(p,.26*i,.05,.442,.116,.2,.04,ink)
  box(p,.26*i-.02,.1,.47,.05,.06,.01,white,1)
  box(p,.37*i,-.105,.45,.15,.06,.03,0xff3b45)
  box(p,.11*i,-.14,.452,.22,.2,.04,white)
  box(p,.31*i,-.45,.32,.25,.16,.29,white)
 box(p,0,-.07,.49,.115,.08,.04,ink)
def hero(p,t,j,run,carry):
 b=p@T(0,1.52+.07*abs(sin(t*10))*run)
 box(b,0,.27,0,1.35,1.34,.75,red)
 box(b,0,.27,-.57,1.04,1.13,.5,ink)
 box(b,0,.28,-.84,.7,.45,.05,cyan,1.5)
 box(b,0,.87,0,1.58,.31,.97,0xba1129)
 box(b,0,.06,.39,.86,.36,.05,0xd31c20)
 for i in [-1,1]:
  box(b,i*.23,.58,.43,.055,.43,.045,white)
  arm=b@T(i*.95,.71,0,(-1.22 if carry else -j*2+i*sin(t*10)*run*.96),0,i*(.12+.55*j))
  box(arm,0,-.4,0,.55,.99,.69,red)
  box(arm,0,-.89,0,.57,.18,.71,white)
  box(arm,0,-1.17,0,.51,.43,.59,gold)
  leg=b@T(i*.35,-.33,0,i*(sin(t*10)*run*.85+j*.86))
  box(leg,0,-.46,0,.64,1.02,.67,0x293451)
  box(leg,0,-.96,.07,.67,.38,.89,red)
  box(leg,0,-1.12,.07,.7,.14,.93,white)
 h=b@T(0,1.55,0,-.035+.06*cos(t*4)+.38*ease((t-5.4)/.5)*(1-ease((t-6.4)/.48)),.19*sin(t*3))
 box(h,0,0,0,1.33,1.18,1.18,gold)
 for i in [-1,1]:
  box(h,i*.29,.01,.601,.092,.21 if t%3>.11 else .04,.04,ink)
  box(h,i*.72,.1,0,.24,.66,.63,ink)
  box(h,i*.855,.1,0,.055,.38,.39,cyan,1.5)
  box(h,i*.62,.54,0,.2,.53,1.13,ink)
 for i in range(-4,5):box(h,i*.056,-.28+.006*i*i,.61,.068,.056,.03,ink,rz=.19*i)
 box(h,0,.68,0,1.54,.45,1.34,ink)
 for i in range(5):box(h,(i-2)*.31,.62+.09*cos(i*4),.48,.35,.54,.53,0x241d35,rz=-.36)
 box(h,0,.94,0,1.68,.13,.36,red)
 if carry:cat(b@T(0,.45,1.19),t)
def island(x,y,t,k):
 p=T(x,y,0)
 c=cyan if k==3 else 0xff4b12
 box(p,0,-1,0,5,1.8,5,0x342543)
 box(p,0,-.23,0,5.2,.12,5.2,c,1.8)
 box(p,0,-.07,0,5.32,.19,5.32,0x59466a)
 for i in range(-2,3):
  for a in range(-2,3):
   box(p,i,.04,a,.97,.09,.97,0x68587b)
   box(p,i,.105,a,.43,.06,.43,0x79678d)
 for i in [-1,1]:
  box(p,i*2.52,.05,0,.09,.05,5,c,1.6)
  box(p,0,.05,i*2.52,5,.05,.09,c,1.6)
 for i in range(3):box(p,0,-2-i*.47,0,4-i,.5,4-i,0x251b3f,ry=.12*i)
 if k==3:
  for i in [-1,1]:
   box(p,0,2.8,2*i,.4,5.6,.4,ink)
   box(p,-.25,2.8,2*i,.11,5.6,.2,cyan,2)
  for i in range(10):
   for a in range(2):box(p,0,5.5+.4*a,(i-4.5)*.4,.41,.4,.4,white if (i+a)%2 else ink)


def frame(t):
 items.clear()
 u=sat((t-2.25)/1.3);v=sat((t-4)/1.45);a=sat((t-8)/3.8)
 x=-1+2.4*sat((t-1.25))+6*u+1.3*sat((t-3.55)/.45)+6.6*v+1.4*ease((t-7.4)/.6)+13.15*a
 j=4*u*(1-u)+4*v*(1-v)+4*a*(1-a)
 y=.14+3.1*j+2*4*a*(1-a)+2.7*abs(sin(2*pi*a))-2.8*4*a*(1-a)
 yaw=pi/2*(1-ease((t-11.9)/.85))-.25*ease((t-5.5)/.6)
 if t>7:yaw+=.25*ease((t-7)/.5)
 p=T(x,y,0,0,yaw,-.13*j)
 hero(p,t,j,float(1.25<t<5.46 or 7.5<t<8),t>=6.85)
 if t<6.85:
  m=ease((t-6.12)/.73)
  cat(T(16.65-.20*m,.72+.16*abs(sin(6*t))+1.46*m+sin(pi*m),.26*m,0,-.27+1.58*m),t)
  for yy,hh in ([(2.02,.54),(1.56,.17)] if t<6.12 else []):box(I,16.65,yy+.1*sin(t*7),0,.18,hh,.19,gold,1.6)
 for k,xx in enumerate((0,8,16,32)):island(xx,-7*ease((t-[2.35,4.12,8.05,80][k])/.86),t,k)
 box(I,16,-5,0,160,1,140,red,-1)
 r=random.Random(5)
 for i in range(54):
  xx=r.uniform(-40,72);z=r.choice([-1,1])*r.uniform(14,41);h=r.uniform(4,21)
  box(I,xx,h/2-6,z,3,h,3,0x25214c)
  box(I,xx,h-6,z,3.1,.12,3.1,cyan if i%2 else gold,1.2)
  for k in range(int(h/2)):
   box(I,xx,h-7-k*2,z,3.02,.17,3.02,0xff8761 if k%3 else cyan,.96)
 for i in range(200):
  xx=r.uniform(-6,41);z=r.uniform(-10,8);yy=(r.uniform(0,12)+t*r.uniform(1,3))%12-5
  box(I,xx,yy,z,.046,.095,.04,gold,1.9,rz=.4*t)
 if 8<t<11.8:
  for i in range(52):
   q=i/52;box(I,x-3*q,y+1.8+q*(a-.5)*5+sin(i*4+t*21)*.33,.39*cos(i),.29,.15*(1-q),.15,cyan if i%3 else white,1.7)
 if t>=11.8:
  for i in range(156):
   xx=r.uniform(-4,4);z=r.uniform(-2,2);s=t-11.8
   box(I,31+xx,min(1,s*2)*r.uniform(4,10)-1.12*s*s+2*s,z,.13,.27,.06,r.choice([gold,red,cyan,white]),1.3,rx=i+t*4,rz=i+t*6)
  for l,row in enumerate(['0110110','1111111','1111111','0111110','0011100','0001000']):
   for k,c in enumerate(row):
    if c=='1':box(I,x+.15*(k-3),5.18-.15*l+.12*sin(t*6),0,.153,.153,.17,0xff184b,1.3)
 aim=vec(x,y+1.95,0)
 if 5.46<=t<6.85:aim+=vec(0,-.17,0)*(1-ease((t-6.12)/.73))
 if t<1.25:aim=vec(16.65,1.1,0);off=vec(-1,.47,3.55-t*.85)
 elif t<2.25:off=vec(6.5-t,.2,2.72)
 elif t<3.55:off=vec(2,3,8);aim+=vec(.9,-.85,0)
 elif t<5.46:off=vec(4-1.7*(t-3.55),1.4,7.4);aim+=vec(1,-.66,0)
 elif t<7.5:off=vec(3,.8,5.6-.45*(t-5.46));aim+=vec(.65,-.07,0)
 elif t<9.88:off=vec(3,4,8.6);aim+=vec(.85,-.98,0)
 elif t<11.8:off=vec(5.8-(t-9.88)*2,-.65,6.25);aim+=vec(.42,0,0)
 else:off=vec(-4*(1-ease((t-11.8)/1.7)),1,7.6-.73*(t-11.8));aim+=vec(0,.42,0)
 eye=aim+off
 inst.write(np.asarray(items,'f').tobytes());N=len(items)
 ctx.enable(gl.DEPTH_TEST)
 center=vec(x if t>1.25 else 16,0,0);sun=np.diag([1/18,1/18,-1/60,1])@view(center+vec(-11,20,-9),center);sun[2,3]-=.41
 def mat(p,key,m):p[key].write(m.T.astype('f').tobytes())
 sf.use();sf.clear(depth=1);mat(dp,'vp',sun);vd.render(instances=N)
 f=1.53;proj=np.array([[f*H/W,0,0,0],[0,f,0,0],[0,0,-1.002,-.2],[0,0,-1,0]])
 fb.use();fb.clear(0,0,0,0,depth=1);mat(pr,'vp',proj@view(eye,aim));mat(pr,'sun',sun);pr['eye'].value=tuple(eye);pr['t'].value=t;shadow.use(0);pr['sm'].value=0;va.render(instances=N)
 out.use();ctx.disable(gl.DEPTH_TEST);tex.use(0);sk.use(1);post['img'].value=0;post['sky'].value=1;post['pitch'].value=.15*off[1];post['flash'].value=.65*max([sat(1-(t-k)*6) for k in [0,3.55,5.46,9.9,11.8] if t>=k]);quad.render(vertices=3)
 im=Image.frombytes('RGB',(W,H),out.read(components=3,alignment=1)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 dr=ImageDraw.Draw(im)
 def label(s,pos,size,color):
  ft=ImageFont.truetype('ariblk.ttf',int(W*size))
  for dy,c in [(W//106,'#120d28'),(0,color)]:dr.text((W/2,H*pos+dy),s,font=ft,fill=c,anchor='mm',stroke_width=int(W*.009),stroke_fill='#120d28')
 if t<2.25:label('SAVE KITTY!',.8,.116,'#ffdf34')
 elif t<11.8:
  label('LAVA RUN   /   '+format(11.8-t,'04.1f'),.108,.05,'white')
  dr.rounded_rectangle((W*.17,H*.143,W*.83,H*.157),6,'#21172d')
  dr.rounded_rectangle((W*.17,H*.143,W*(.18+.65*sat(x/31)),H*.157),6,'#20ffff')
  if 6.85<t<7.94:label('GOT YOU!',.79,.097,'#ffd32d')
  if 9.79<t<11.1:label('DOUBLE JUMP!',.8,.093,'#38ffff')
 elif t>12.24:label('+1 BEST FRIEND',.815,.084,'#ffdf39')
 return im
if len(sys.argv)>1:
 grid=Image.new('RGB',(5*W,2*H))
 for i,s in enumerate([.6,1.7,3,4.7,5.9,7.1,8.8,10.6,12.6,14.8]):grid.paste(frame(s),(i%5*W,i//5*H))
 grid.resize((1100,782)).save('check.jpg',quality=93)
else:
 proc=subprocess.Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 720x1280 -r 24 -i - -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p silent.mp4'.split(),stdin=subprocess.PIPE)
 for i in range(360):
  proc.stdin.write(frame(i/24).tobytes())
  if i%24==0:print(i,flush=True)
 proc.stdin.close();sys.exit(proc.wait())
