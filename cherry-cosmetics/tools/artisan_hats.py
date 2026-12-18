"""Original 1.4.0 artisan polygon hats. Emits custom mesh JSON, pixel atlases and accurate thumbnails."""
from pathlib import Path
import math,json,numpy as np
from PIL import Image,ImageDraw
A=Path(__file__).resolve().parents[1]/'src/main/resources/assets/cherrycosmetics'
(A/'meshes').mkdir(exist_ok=True)
PI=math.pi
# Intentional pixel-weave palettes; no copied art.
P={
 'goldstraw':((158,99,29),(255,218,122),'weave'),
 'palestraw':((198,129,42),(255,238,156),'weave'),
 'strawedge':((105,59,23),(230,167,68),'braid'),
 'understraw':((84,48,20),(191,126,49),'weave'),
 'strawdark':((135,76,23),(225,170,71),'weave'),
 'scarlet':((92,15,37),(218,54,71),'cloth'),
 'scarletlight':((139,25,48),(250,92,102),'cloth'),
 'scarletshadow':((62,12,30),(143,34,52),'cloth'),
 'indigo':((21,35,86),(87,134,191),'cloth'),
 'indigolight':((34,66,125),(119,174,223),'cloth'),
 'ribbontrim':((111,23,42),(209,85,79),'seam'),
 'gold':((122,66,20),(255,230,130),'metal'),
 'bronze':((65,36,23),(185,123,60),'metal'),
 'cream':((176,152,112),(255,246,214),'cloth'),
 'pink':((159,46,99),(255,184,218),'cloth'),
 'rose':((94,20,56),(230,86,143),'cloth'),
 'sakurablush':((218,98,148),(255,218,229),'cloth'),
 'amber':((87,45,21),(247,198,112),'panel'),
 'amberedge':((44,26,17),(151,96,49),'braid'),
 'ivory':((137,136,137),(255,252,238),'panel'),
 'ivoryedge':((99,92,87),(210,201,181),'braid'),
 'ink':((20,23,39),(107,113,139),'panel'),
 'inkedge':((12,12,24),(62,67,86),'braid'),
 'sakura_panel':((107,32,68),(237,160,186),'panel'),
 'sakura_edge':((57,21,45),(153,59,93),'braid'),
 'navy':((11,28,64),(48,90,144),'cloth'),
 'ocean':((10,74,151),(78,174,225),'scales'),
 'oceanlight':((22,114,186),(138,225,249),'scales'),
 'oceandeep':((11,35,94),(50,121,176),'scales'),
 'water':((70,156,194),(212,251,246),'cloth'),
 'white':((157,190,195),(255,255,242),'cloth'),
 'black':((9,13,25),(45,50,68),'cloth'),
 'fox':((133,45,17),(251,165,73),'fur'),
 'foxdeep':((61,22,18),(174,79,31),'fur'),
 'foxcream':((169,137,89),(255,247,205),'fur'),
 'coral':((156,53,117),(254,168,208),'scales'),
 'gill':((87,23,77),(227,94,172),'scales'),
 'blush':((202,66,113),(255,197,225),'cloth'),
 'lacquer':((12,18,33),(69,81,120),'metal'),
 'moon':((90,122,160),(236,247,255),'metal'),
 'violet':((42,20,86),(145,92,201),'cloth'),
 'jade':((19,80,74),(107,212,159),'metal'),
}
# Every tile uses 16x16 hand-directed pixel clusters and a restricted five-shade palette.
# Restrict contrast, avoid noise on tiny facial details, make the texture scale coherent.
T=64;W=512;H=512;tiles={}
atlas=Image.new('RGBA',(W,H),(0,0,0,0))
for i,(name,(lo,hi,kind)) in enumerate(P.items()):
 x0=(i%8)*T;y0=(i//8)*T;tiles[name]=(x0,y0)
 y,x=np.mgrid[0:16,0:16];u=x/15;v=y/15
 cluster=((x//2)*7+(y//2)*11+i*3)%11/11
 if kind=='weave':
  # longer, offset strips of straw and small highlights between bands
  t=.48+.20*((y%4)<2)+.18*((x+((y//2)%2)*3)%7<4)+.09*(cluster-.5)
  t-=.13*((y%4)==3)
 elif kind=='panel':
  # bamboo slats: wide natural golden panels, weathered lower edge, a few grain streaks.
  t=.44+.28*np.sin(np.pi*u)+.09*((x%5)<2)+.10*(cluster-.5)
  t-=.20*(v>.83)+.18*((x==0)|(x==15))
 elif kind=='braid':
  t=.40+.23*((x//2+y//2)%2)+.14*((x+y)%5==0)
 elif kind=='scales':
  t=.55+.19*np.sin((x+y*1.3)/4)+.13*((x//3+y//2)%2)+.08*(cluster-.5)
 elif kind=='fur':
  t=.52+.17*np.sin(x*.31+y*.63)+.14*((x%4==2)&(y%4<2))+.10*(cluster-.5)
 elif kind=='metal':
  t=.42+.33*((v>.14)&(v<.35))+.11*((x%6)<1)
 elif kind=='seam':
  t=.44+.22*((x//2+y//3)%2)+.10*((y%8)<2)
 else:
  t=.63+.12*np.sin(np.pi*v)-.09*(v>.85)+.055*((x+y)%6==0)
 if name in ('cream','white','black','navy'):
  t=.75+.06*((x//4+y//4)%2)
 if name=='black': t=.17+.06*((x//4+y//4)%2)
 t=np.round(np.clip(t,0,1)*5)/5
 rgb=np.array(lo)+t[...,None]*(np.array(hi)-lo)
 patch=np.concatenate([rgb,np.full((16,16,1),255)],axis=2).astype('uint8')
 atlas.paste(Image.fromarray(patch,'RGBA').resize((T,T),Image.Resampling.NEAREST),(x0,y0))
def uv(mat,u,v):
 x,y=tiles[mat];return ((x+1+u*61)/W,(y+1+v*61)/H)
def vec(x):return np.array(x,float)
def norm(x):
 l=np.linalg.norm(x);return x/l if l>1e-8 else np.array([0,-1.,0])
class Mesh:
 def __init__(self):self.q=[]
 def quad(self,points,mat,desired=None,coords=None):
  p=np.array(points,float)
  # Four-sided UV islands share a fixed physical texel density, scaled to the dimensions.
  # Crop the atlas rather than tiling the entire material over a tiny seam or rivet.
  if coords is None:
   a=min(.98,max(.07,np.linalg.norm(p[1]-p[0])/12))
   b=min(.98,max(.07,max(np.linalg.norm(p[3]-p[0]),np.linalg.norm(p[2]-p[1]))/12))
   ox=(1-a)*.15;oy=(1-b)*.12
   coords=[(ox,oy),(ox+a,oy),(ox+a,oy+b),(ox,oy+b)]
  n=norm(np.cross(p[1]-p[0],p[2]-p[0]))
  if desired is not None and np.dot(n,desired)<0:p=p[[0,3,2,1]];coords=[coords[i] for i in [0,3,2,1]];n=-n
  self.q.append((p,np.array([uv(mat,*x) for x in coords]),n))
 def box(self,x,y,z,w,h,d,mat):
  pts=np.array([(x,y,z),(x+w,y,z),(x+w,y+h,z),(x,y+h,z),(x,y,z+d),(x+w,y,z+d),(x+w,y+h,z+d),(x,y+h,z+d)])
  for idx,n in [([0,1,2,3],[0,0,-1]),([5,4,7,6],[0,0,1]),([4,0,3,7],[-1,0,0]),([1,5,6,2],[1,0,0]),([4,5,1,0],[0,-1,0]),([3,2,6,7],[0,1,0])]:self.quad(pts[idx],mat,n)
 def connect(self,ring1,ring2,mat,normal_mode='out',texrange=(0,1)):
  n=len(ring1);a,b=texrange
  for i in range(n):
   j=(i+1)%n;ps=[ring1[i],ring1[j],ring2[j],ring2[i]]
   midpoint=np.mean(ps,axis=0); radial=norm([midpoint[0],0,midpoint[2]])
   if normal_mode=='up':desired=[0,-1,0]
   elif normal_mode=='down':desired=[0,1,0]
   else:desired=radial
   width=min(1.,max(.14,np.linalg.norm(ps[1]-ps[0])/8));start=(1-width)*((i*3)%5)/5
   self.quad(ps,mat,desired,[(start,a),(start+width,a),(start+width,b),(start,b)])
 def close(self,ring,y,mat,top=True):
  # degenerate fourth vertex produces ordinary triangle in Minecraft's quad stream.
  c=np.array([0,y,0.])
  for i in range(len(ring)):
   self.quad([c,ring[i],ring[(i+1)%len(ring)],ring[(i+1)%len(ring)]],mat,[0,-1 if top else 1,0],[(.5,.5),(0,0),(1,0),(1,0)])
 def emit(self,id):
  result={'quads':[{'normal':[round(float(t),7) for t in n],'vertices':[[round(float(t),6) for t in (*p[i],*uvv[i])] for i in range(4)]} for p,uvv,n in self.q]}
  (A/'meshes'/f'{id}.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
  atlas.save(A/'textures/wearables'/f'mesh_{id}.png')
def ring(rx,rz,y,n=16,power=2,scallop=0,tilt=0,offset=(0,0)):
 out=[]
 for i in range(n):
  t=2*PI*i/n+PI/n;cx=math.cos(t);sz=math.sin(t)
  k=2/power;x=math.copysign(abs(cx)**k,cx)*rx;z=math.copysign(abs(sz)**k,sz)*rz
  yy=y+scallop*math.cos(4*t)+tilt*math.sin(t)
  out.append(np.array([x+offset[0],yy,z+offset[1]]))
 return np.array(out)
def plate(m,points,offset,front,back=None):
 p=np.array(points,float);d=np.array(offset,float);pc=p.mean(0);pb=p+d;bc=pb.mean(0)
 for i in range(len(p)):
  k=(i+1)%len(p)
  m.quad([pc,p[i],p[k],p[k]],front,-d,[(.5,.5),(0,0),(1,0),(1,0)])
  m.quad([bc,pb[i],pb[k],pb[k]],back or front,d,[(.5,.5),(0,0),(1,0),(1,0)])
  m.quad([p[i],p[k],pb[k],pb[i]],back or front)
def flower(m,x,y,z,rad=1.0,base='sakurablush'):
 for i in range(5):
  ang=2*PI*i/5-PI/2;v=np.array([math.cos(ang),math.sin(ang)]);t=np.array([-v[1],v[0]])
  points=[v*.24-t*.22,v*.68-t*.41,v*rad-t*.24,v*(rad+.08),v*rad+t*.24,v*.68+t*.41,v*.24+t*.22]
  plate(m,[[x+a,y+b,z] for a,b in points],(0,0,.14),base,'rose')
 m.box(x-.28,y-.27,z-.14,.56,.54,.24,'gold')
def elliptical_rim(rx,rz,y,n,power,variation=.13,tilt=0):
 q=ring(rx,rz,y,n,power,0,tilt)
 for i,v in enumerate(q):
  q[i,[0,2]]*=1 + (variation/rx)*((i*3)%5-2)/2
  q[i,1]+=.06*((i%3)-1)
 return q
def straw(wide=False):
 m=Mesh();n=16;rad=12.10 if wide else 10.45;rz=rad-.85
 # Substantial rounded-square crown with beveled shoulder and concave straw top.
 h=-14.4 if wide else -12.65; power=7 if not wide else 3.6
 crown=[ring(3.55,3.35,h+.10,n,power),ring(4.5,4.2,h-.06,n,power),
        ring(5.05,4.72,h+.70,n,power),ring(5.20,4.91,-10.65,n,power),ring(5.48,5.08,-8.6,n,power)]
 m.close(crown[0],h+.18,'palestraw')
 m.connect(crown[0],crown[1],'strawdark','up');m.connect(crown[1],crown[2],'palestraw','up')
 m.connect(crown[2],crown[3],'goldstraw',texrange=(0,.7));m.connect(crown[3],crown[4],'goldstraw',texrange=(.7,1))
 bandmat='indigo' if wide else 'scarlet';bandlight='indigolight' if wide else 'scarletlight';banddark='navy' if wide else 'scarletshadow'
 ribbon=[ring(5.34,4.99,-10.98,n,power),ring(5.57,5.18,-10.70,n,power),
         ring(5.58,5.20,-8.99,n,power),ring(5.45,5.12,-8.80,n,power)]
 m.connect(ribbon[0],ribbon[1],bandlight);m.connect(ribbon[1],ribbon[2],bandmat);m.connect(ribbon[2],ribbon[3],banddark)
 # Inlaid doubled ribbon seams in contrasting trim.
 for y in [-10.76,-9.10]:
  a=ring(5.58,5.20,y,n,power);b=ring(5.59,5.21,y+.14,n,power);m.connect(a,b,'gold' if wide else 'ribbontrim')
 # Continuous broad brim. Sombrero flares upward at the outer edge, creating a distinct silhouette.
 shape=3.0 if wide else 4.5
 yy=-9.65 if wide else -8.12
 brim=[ring(5.23,4.94,-8.83,n,shape),ring(6.2,5.8,-8.62,n,shape),
       ring(rad*.74,rz*.74,-8.45,n,shape,.06),ring(rad*.9,rz*.9,-9.1 if wide else -8.53,n,shape,.08),
       elliptical_rim(rad,rz,yy,n,shape,.50 if not wide else .20,.23),
       elliptical_rim(rad+.08,rz+.08,yy+.37,n,shape,.28 if not wide else .13,.15),
       elliptical_rim(rad-.35,rz-.35,yy+.58,n,shape,.20,.14)]
 for i,mat in enumerate(['palestraw','goldstraw','palestraw','goldstraw']):m.connect(brim[i],brim[i+1],mat,'up')
 m.connect(brim[4],brim[5],'strawedge');m.connect(brim[5],brim[6],'strawdark')
 m.connect(brim[6],ring(4.6,4.35,-8.26,n,shape),'understraw','down')
 # Fine, distinct outward-cut straw ends & broad radial woven seams.
 for k in range(n):
  a,b=brim[4][k],brim[4][(k+1)%n]
  outward=norm([(a[0]+b[0])/2,0,(a[2]+b[2])/2])
  for l in range(4):
   p0=a+(b-a)*((l+.10)/4);p1=a+(b-a)*((l+.81)/4)
   length=(.30+((k*7+l*3)%7)*.14) if not wide else .12+((k+l)%4)*.06
   q0=p0+outward*length+np.array([0,.045*((l%3)-1),0]);q1=p1+outward*length+np.array([0,.08,0])
   m.quad([p0,p1,q1,q0],'palestraw' if l%3==0 else 'goldstraw',[0,-1,0])
  if wide:
   # Sixteen golden stitched diamonds on the raised brim.
   q=brim[3][k]*.42+brim[4][k]*.58; q=q+[0,-.045,0]
   tangent=norm([-(q[2]),0,q[0]])
   m.quad([q-outward*.35,q+tangent*.29,q+outward*.35,q-tangent*.29],'gold',[0,-1,0])
 # Sakura clasp in front and folded ribbon knot at the back. Not a replica of the reference hat.
 if wide:
  m.box(2.4,-10.85,-5.30,1.35,1.05,.30,'gold');m.box(2.67,-10.60,-5.64,.81,.56,.23,'jade')
 else:flower(m,2.52,-9.97,-5.46,.88,'sakurablush')
 for sx in [-1,1]:
  plate(m,[[0,-10.4,5.27],[sx*1.9,-11.15,5.22],[sx*2.08,-10.06,5.32],[sx*.6,-9.94,5.33]],(0,0,.4),bandlight,banddark)
  plate(m,[[sx*.2,-10.0,5.36],[sx*.9,-10.0,5.48],[sx*1.4,-8.05,5.56],[sx*.85,-8.38,5.70]],(0,0,.16),bandmat,banddark)
 m.box(-.43,-10.63,5.35,.86,.92,.6,banddark)
 return m

def kasa(mat,edge,ornament='gold'):
 m=Mesh();n=12
 # Continuous, faceted woven umbrella shape with a subtly curled rolled hem.
 # The lower profile is broad and curved, not a series of steps.
 spec=[(0.82,-16.0),(2.65,-15.38),(5.15,-13.92),(7.7,-12.1),(10.02,-10.5),(11.45,-8.95)]
 rings=[ring(rad,rad-.08,y,n,2,.07*(rad/10)) for rad,y in spec]
 rings[-1]=elliptical_rim(11.45,11.37,-8.95,n,2,.31,.16)
 m.close(rings[0],-16.15,edge)
 for i in range(5):m.connect(rings[i],rings[i+1],mat,'up',(i/5,(i+1)/5))
 roll0=elliptical_rim(11.57,11.49,-8.78,n,2,.31,.16);roll1=elliptical_rim(11.35,11.27,-8.48,n,2,.31,.16)
 m.connect(rings[-1],roll0,edge);m.connect(roll0,roll1,edge)
 inner=ring(4.49,4.35,-8.36,n,3.0);m.connect(roll1,inner,'understraw' if mat=='amber' else edge,'down')
 m.connect(inner,ring(4.49,4.35,-9.34,n,3.0),edge)
 # Eight dark structural bindings, with a second slender glint for depth.
 for k in range(0,n,2):
  for i in range(5):
   a=rings[i][k].copy();b=rings[i+1][k].copy();a[1]-=.07;b[1]-=.07
   tangent=norm([-(a[2]+b[2]),0,a[0]+b[0]])
   w0=.082+.019*i;w1=.11+.022*i
   m.quad([a-tangent*w0,a+tangent*w0,b+tangent*w1,b-tangent*w1],edge,[0,-1,0])
   a[1]-=.018;b[1]-=.018
   m.quad([a-tangent*(w0*.55),a-tangent*(w0*.30),b-tangent*(w1*.30),b-tangent*(w1*.55)], 'bronze' if mat=='amber' else 'moon' if mat=='ivory' else 'violet' if mat=='ink' else 'rose',[0,-1,0])
 # A tiny woven crown cap fastened to a distinctive central ornament.
 cap0=ring(.49,.49,-16.58,n);cap1=ring(.96,.96,-16.15,n);cap2=ring(1.32,1.32,-15.84,n)
 m.close(cap0,-16.60,ornament);m.connect(cap0,cap1,edge,'up');m.connect(cap1,cap2,edge)
 # Lacing and rivet accents originate in our own design, not copied from the clip.
 for k in range(0,n,4):
  t=2*PI*(k+.5)/n;out=np.array([math.cos(t),0,math.sin(t)]);tan=np.array([-math.sin(t),0,math.cos(t)])
  p=out*9.40+np.array([0,-10.96,0]);q=out*10.08+np.array([0,-10.50,0])
  m.quad([p-tan*.23,p+tan*.23,q+tan*.21,q-tan*.21],ornament,[0,-1,0])
 # Tufts extend from the woven outer hem; alternate the cut lengths and colors.
 for k in range(n):
  a,b=rings[-1][k],rings[-1][(k+1)%n]
  outward=norm([a[0]+b[0],0,a[2]+b[2]])
  for t in range(5):
   p=a+(b-a)*((t+.06)/5);q=a+(b-a)*((t+.89)/5)
   length=.17+((k*7+t*5)%6)*.15
   shift=outward*length+np.array([0,.16+length*.23,0])
   m.quad([p,q,q+shift,p+shift],mat if t%3 else edge,[0,-1,0])
 # Interior fabric straps visible under the brim at the sides.
 for side in [-1,1]:
  plate(m,[[side*4.50,-9.00,-.75],[side*4.76,-8.80,.4],[side*4.61,-6.8,.7],[side*4.48,-6.9,-.08]],(.025,0,.20),'rose' if mat=='sakura_panel' else edge)
 if mat=='sakura_panel':
  # Left-front blossom cluster and asymmetric hanging silk charm.
  flower(m,-6.6,-10.2,-6.3,.96,'sakurablush');flower(m,-5.5,-11.0,-6.0,.62,'pink')
  plate(m,[[-7.05,-9.1,-5.9],[-6.58,-9.1,-5.9],[-6.75,-5.8,-5.82],[-7.23,-6.14,-5.82]],(0,0,.15),'rose','sakura_edge')
  m.box(-7.02,-6.35,-6.1,.42,.49,.28,'gold')
 return m

def ray():
 m=Mesh();n=12
 # A soft, sculpted manta silhouette. Cool blue top, turquoise scalloped belly.
 r0=ring(3.4,2.9,-12.98,n,4.0);r1=ring(4.8,4.4,-12.25,n,5.0);r2=ring(5.3,4.8,-9.55,n,5.0);r3=ring(4.6,4.2,-8.30,n,4.3)
 m.close(r0,-13.0,'oceanlight');m.connect(r0,r1,'oceanlight','up');m.connect(r1,r2,'ocean');m.connect(r2,r3,'water');m.close(r3,-8.30,'white',False)
 for s in [-1,1]:
  # Thick swept wings with hollow rounded outline; triangulated curved surfaces and pale belly.
  pts=np.array([[s*3.4,-11.58,-2.62],[s*6.9,-11.15,-3.5],[s*10.4,-10.1,-1.68],[s*12.1,-9.9,-.24],[s*9.2,-9.12,2.7],[s*5.7,-8.8,4.14],[s*3.7,-9.55,2.56]])
  c=np.array([s*6.65,-10.7,-.1]);lower=pts.copy();lower[:,1]+=1.05;cb=c.copy();cb[1]+=1.27
  for i in range(len(pts)):
   j=(i+1)%len(pts)
   m.quad([c,pts[i],pts[j],pts[j]],'oceanlight' if i in (0,1,2) else 'ocean',[0,-1,0])
   m.quad([cb,lower[i],lower[j],lower[j]],'water',[0,1,0]);m.quad([pts[i],pts[j],lower[j],lower[i]],'oceandeep')
  # eyes are beveled black plaques with gleam, cheeks and small light blue brows.
  x=s*2.65
  m.box(x-.83,-11.97,-4.87,1.66,1.55,.29,'oceandeep')
  m.box(x-.64,-11.83,-5.18,1.28,1.25,.25,'black')
  m.box(x-.51,-11.74,-5.45,.42,.42,.17,'white')
  m.box(x+.26,-10.96,-5.44,.22,.21,.15,'water')
  m.box(s*3.62-.48,-10.0,-4.68,.96,.46,.24,'water')
  # curved antenna-like cephalic fins: volume, tapered base, ice-blue tip.
  x=s*2.1
  points=[[x-.75,-13.1,-1.1],[x+.75,-13.1,-1.1],[x+.64,-14.85,.1],[x+.25,-15.42,.65],[x-.25,-15.25,.61],[x-.62,-14.1,-.28]]
  plate(m,points,(0,0,.52),'oceanlight','ocean')
  m.box(x-.28,-15.15,.42,.56,.49,.54,'water')
 # little smile with lower pale lip
 m.box(-.92,-10.60,-5.03,1.84,.32,.30,'navy')
 m.box(-1.16,-10.28,-4.93,2.32,.37,.31,'white')
 # Tapered flexible-looking tail with a small crest, entirely solid.
 plate(m,[[-1.40,-10.38,4.2],[1.40,-10.38,4.2],[.98,-10.15,7.13],[.38,-9.94,10.45],[-.38,-9.94,10.45],[-.65,-10.22,7.13]],(0,.29,0),'ocean','water')
 return m

def animal(fox=True):
 m=Mesh();n=12
 primary='fox' if fox else 'coral';secondary='foxdeep' if fox else 'gill';light='foxcream' if fox else 'blush'
 r0=ring(3.85,3.50,-12.9,n,8);r1=ring(4.80,4.55,-12.55,n,8);r2=ring(5.10,4.72,-11.8,n,8);r3=ring(4.94,4.63,-8.74,n,8);r4=ring(4.51,4.28,-8.26,n,6)
 m.close(r0,-12.93,primary);m.connect(r0,r1,primary,'up');m.connect(r1,r2,primary);m.connect(r2,r3,primary);m.connect(r3,r4,light);m.close(r4,-8.26,light,False)
 for s in [-1,1]:
  x=s*2.55
  if fox:
   # Stepped cheek ruff and pale eye patch follow the front plane.
   cheek=[[s*1.26,-10.8,-4.77],[s*3.6,-11.15,-4.62],[s*4.72,-10.48,-4.19],[s*4.32,-8.9,-4.31],[s*2.28,-8.75,-4.73]]
   plate(m,cheek,(0,0,.29),'foxcream','foxcream')
   # Chunky triangular ears taper to dark tips, with inner pink fur.
   base=[[s*1.80,-13.12,-3.05],[s*4.68,-13.15,-2.64],[s*4.02,-16.18,-2.02],[s*3.25,-16.03,-2.34]]
   plate(m,base,(0,.12,1.55),'fox','foxdeep')
   inner=[[s*2.31,-13.48,-3.20],[s*4.08,-13.55,-2.90],[s*3.78,-15.15,-2.38]]
   plate(m,inner,(0,0,.17),'rose','foxdeep')
   top=[[s*3.42,-16.06,-2.56],[s*4.15,-15.93,-2.33],[s*4.02,-16.18,-2.03],[s*3.25,-16.03,-2.34]]
   plate(m,top,(0,.04,1.15),'foxdeep','foxdeep')
   m.box(x-.70,-11.88,-4.78,1.40,1.22,.28,'black')
   m.box(x-.60,-11.78,-5.06,.40,.42,.19,'cream')
   m.box(x-.80,-12.52,-4.71,1.61,.38,.21,'foxdeep')
  else:
   # Three short wide coral feather-gills on each side, layered & scalloped.
   for i in range(3):
    root=np.array([s*4.34,-12.73+i*1.56,-1.41]);tip=np.array([s*(8.1-i*.48),-14.34+i*2.27,-1.65])
    pts=[root,root+[0,.72,.10],tip+[s*.20,1.25,.18],tip+[s*.64,.8,.1],tip+[s*.53,.08,0],tip]
    plate(m,pts,(0,0,.76),'gill','blush')
    tippts=[tip+[0,.1,-.03],tip+[s*.35,.05,-.03],tip+[s*.43,.65,.1],tip+[s*.1,.85,.1]]
    plate(m,tippts,(0,0,.78),'sakurablush','gill')
   m.box(x-.76,-11.69,-4.80,1.52,1.35,.32,'rose');m.box(x-.59,-11.55,-5.16,1.18,1.07,.27,'black')
   m.box(x-.50,-11.45,-5.45,.43,.42,.15,'white')
   m.box(s*3.3-.47,-10.25,-4.79,.94,.46,.22,'blush')
 if fox:
  # Raised muzzle with a beveled mask and a small black nose.
  pts=[(-1.84,-10.65,-4.87),(1.84,-10.65,-4.87),(2.30,-9.64,-5.44),(1.55,-8.98,-5.70),(-1.55,-8.98,-5.70),(-2.30,-9.64,-5.44)]
  plate(m,pts,(0,0,.63),'foxcream','foxcream')
  m.box(-.70,-10.30,-5.86,1.4,.72,.40,'black');m.box(-.16,-9.59,-5.84,.32,.43,.16,'foxdeep')
 else:
  m.box(-1.4,-10.04,-4.92,2.8,.35,.22,'rose');m.box(-1.62,-10.33,-4.90,.32,.38,.19,'rose');m.box(1.30,-10.33,-4.90,.32,.38,.19,'rose')
 return m

def kabuto():
 m=Mesh();n=12
 r0=ring(1.25,1.25,-15.8,n,2.1);r1=ring(3.7,3.6,-15.1,n,2.5);r2=ring(5.3,4.95,-13.35,n,3.0);r3=ring(5.55,5.2,-9.45,n,3.0)
 m.close(r0,-15.83,'gold');m.connect(r0,r1,'lacquer','up');m.connect(r1,r2,'lacquer');m.connect(r2,r3,'lacquer')
 m.connect(ring(5.69,5.34,-10.45,n,3.0),ring(5.76,5.41,-9.67,n,3.0),'gold')
 m.connect(ring(5.77,5.41,-9.7,n,3.0),ring(5.37,5.05,-9.12,n,3.0),'lacquer')
 # Three tiers of small lacquered side armor flaps, leaving the face clear.
 for side in [-1,1]:
  for i in range(3):
   y=-10.35+i*1.1;x=side*(5.2+i*.40)
   plate(m,[[x,y,-3.5],[x+side*.9,y+.28,-2.65],[x+side*1.02,y+1.12,3.6],[x,y+.8,4.45]],(side*.29,0,0),'lacquer','navy')
   m.box(x-.14,y+.58,-2.68,.28,.22,6.55,'gold')
 for i in range(3):
  y=-10.1+i*1.0;z=4.8+i*.27
  plate(m,[[-4.7-i*.3,y,z],[4.7+i*.3,y,z],[5.2+i*.3,y+1.04,z+.42],[-5.2-i*.3,y+1.04,z+.42]],(0,0,.24),'lacquer','navy')
  m.box(-4.5-i*.29,y+.80,z+.57,9+i*.58,.18,.17,'gold')
 # Original stylized lunar crest: gold-trim crescent with a cherry medallion.
 inner=2.28;outer=3.63;cy=-15.8
 for i in range(12):
  t0=PI*(.03+.94*i/12);t1=PI*(.03+.94*(i+1)/12)
  a=np.array([outer*math.cos(t0),cy+outer*.75*math.sin(t0),-5.62]);b=np.array([outer*math.cos(t1),cy+outer*.75*math.sin(t1),-5.62])
  c=np.array([inner*math.cos(t1),cy+inner*.75*math.sin(t1),-5.62]);d=np.array([inner*math.cos(t0),cy+inner*.75*math.sin(t0),-5.62])
  plate(m,[a,b,c,d],(0,0,.46),'gold','bronze')
 flower(m,0,-13.73,-6.24,.76,'sakurablush')
 # Tiny narrow golden ribs on helmet shell.
 for k in range(0,n,4):
  for a,b in [(r0[k],r1[k]),(r1[k],r2[k])]:
   a=a+[0,-.08,0];b=b+[0,-.08,0];t=norm([-(a[2]+b[2]),0,a[0]+b[0]])
   m.quad([a-t*.105,a+t*.105,b+t*.165,b-t*.165],'gold',[0,-1,0])
 return m

MODELS={'straw_hat':straw(),'sombrero':straw(True),
 'kasa_amber':kasa('amber','amberedge','bronze'),'kasa_ivory':kasa('ivory','ivoryedge','moon'),
 'kasa_ink':kasa('ink','inkedge','gold'),'kasa_sakura':kasa('sakura_panel','sakura_edge','gold'),
 'azure_ray':ray(),'fox_hat':animal(),'axolotl_hat':animal(False),'moon_kabuto':kabuto()}

# Accurate software orthographic previews of the same polygons and UVs, on a neutral mannequin.
def preview(m,size=256,angle=.32,only_hat=False,rear=False):
 man=Mesh()
 # use bespoke neutral mannequin with subtle natural colors, no game-managed skin
 man.box(-4,-8,-4,8,8,8,'cream');man.box(-4.03,-8.02,-4.03,8.06,2.0,8.06,'black')
 man.box(-4.04,-6.2,3.05,8.08,4.1,1.0,'ink')
 for x in [-4.02,3.39]:man.box(x,-6.1,-3.2,.63,3.6,7,'ink')
 for x in [-2.9,1.5]:
  man.box(x,-4.8,-4.10,1.45,1.02,.13,'white');man.box(x+.46,-4.8,-4.24,.84,1.02,.14,'black')
 man.box(-4,0,-2.15,8,6,4.3,'indigo');man.box(-1.1,0,-2.27,2.2,5.8,.22,'cream')
 for x in [-8.05,4.05]:man.box(x,.12,-2.15,4,5.6,4.3,'navy')
 fs=m.q if only_hat else man.q+m.q;cam=norm([angle,-.36 if only_hat else -.22,1 if rear else -1]);right=norm(np.cross(cam,[0,1,0]));down=np.cross(right,cam)
 def project(p):return np.stack((p@right,p@down),-1)
 xy=np.concatenate([project(p) for p,_,_ in fs]);lo=xy.min(0);hi=xy.max(0);s=size*.89/max(hi-lo);center=(lo+hi)/2
 zbuf=np.full((size,size),-1e9);buf=np.zeros((size,size,4),dtype=np.uint8);at=np.asarray(atlas)
 for p,uvv,normal in fs:
  if normal@cam<-.001:continue
  pp=(project(p)-center)*s+size/2;dep=p@cam
  for ids in ([0,1,2],[0,2,3]):
   a,b,c=pp[ids];tri=np.stack((b-a,c-a),axis=-1)
   if abs(np.linalg.det(tri))<1e-6:continue
   bounds=pp[ids];xmin,ymin=np.maximum(0,np.floor(bounds.min(0))).astype(int);xmax,ymax=np.minimum(size,np.ceil(bounds.max(0))).astype(int)
   if xmin>=xmax or ymin>=ymax:continue
   yy,xx=np.mgrid[ymin:ymax,xmin:xmax];coef=np.stack((xx+.5-a[0],yy+.5-a[1]),-1)@np.linalg.inv(tri).T;u,v=coef[:,:,0],coef[:,:,1]
   z=dep[ids[0]]+u*(dep[ids[1]]-dep[ids[0]])+v*(dep[ids[2]]-dep[ids[0]])
   dst=zbuf[ymin:ymax,xmin:xmax];valid=(u>=0)&(v>=0)&(u+v<=1.00001)&(z>=dst-1e-6)
   if not valid.any():continue
   point=uvv[ids[0]]+u[...,None]*(uvv[ids[1]]-uvv[ids[0]])+v[...,None]*(uvv[ids[2]]-uvv[ids[0]])
   tx=np.clip((point[:,:,0]*W).astype(int),0,W-1);ty=np.clip((point[:,:,1]*H).astype(int),0,H-1)
   col=at[ty,tx].copy();light=.62+.38*max(0,normal@norm([-.35,-.85,-.5]));col[:,:,:3]=(col[:,:,:3]*light).astype('uint8')
   region=buf[ymin:ymax,xmin:xmax];region[valid]=col[valid];dst[valid]=z[valid]
 return Image.fromarray(buf,'RGBA')
for id,m in MODELS.items():
 m.emit(id)
 preview(m,256).resize((128,128),Image.Resampling.LANCZOS).save(A/'textures/gui/previews'/f'wear_{id}.png')
print(f'Generated {len(MODELS)} detailed mesh hats, {sum(len(m.q) for m in MODELS.values())} quads.')
# A larger gallery is optional and is never part of the mod asset paths.
if __name__=='__main__':
 out=Path(__file__).resolve().parents[1]/'artisan-gallery.png'
 sheet=Image.new('RGB',(1500,650),'#22152c');draw=ImageDraw.Draw(sheet)
 labels={'straw_hat':'Golden Straw','sombrero':'Sunwoven Hat','kasa_amber':'Amber Kasa','kasa_ivory':'Ivory Kasa','kasa_ink':'Ink Kasa','azure_ray':'Azure Ray','fox_hat':'Autumn Fox','axolotl_hat':'Coral Axolotl','kasa_sakura':'Sakura Kasa','moon_kabuto':'Moon Kabuto'}
 for i,(id,m) in enumerate(MODELS.items()):
  x=(i%5)*300;y=(i//5)*325
  tile=preview(m,276,.31);sheet.paste(tile,(x+12,y+5),tile);draw.text((x+14,y+288),labels[id],fill='#ffd2ec',stroke_width=0)
 sheet.save(out)
 # Close-up actual geometry from both sides, without the mannequin.
 details=Image.new('RGB',(1320,690),'#22152c');d=ImageDraw.Draw(details)
 for i,id in enumerate(['straw_hat','kasa_amber','azure_ray']):
  for rear in [False,True]:
   t=preview(MODELS[id],320,.47,True,rear)
   x=i*440+60;y=(345 if rear else 0)+4
   details.paste(t,(x,y),t)
   d.text((i*440+16,y+322),labels[id]+(' | Back' if rear else ' | Front'),fill='#ffd2ec')
 details.save(out.with_name('artisan-details.png'))
