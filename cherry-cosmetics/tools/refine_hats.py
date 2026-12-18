"""Original 1.2.0 polygon hats. Emits custom mesh JSON, pixel atlases and accurate thumbnails."""
from pathlib import Path
import math,json,numpy as np
from PIL import Image,ImageDraw
A=Path(__file__).resolve().parents[1]/'src/main/resources/assets/cherrycosmetics'
(A/'meshes').mkdir(exist_ok=True)
PI=math.pi
# Intentional pixel-weave palettes; no copied art.
P={
 'goldstraw':((208,153,59),(244,208,122),'weave'),
 'palestraw':((222,175,82),(255,230,157),'weave'),
 'strawedge':((155,96,39),(220,164,76),'braid'),
 'understraw':((136,88,36),(203,150,71),'weave'),
 'scarlet':((128,27,42),(184,52,61),'cloth'),
 'indigo':((50,64,126),(89,121,174),'cloth'),
 'ribbontrim':((111,23,42),(182,70,62),'seam'),
 'gold':((162,104,37),(255,218,122),'metal'),
 'cream':((193,181,154),(250,240,207),'cloth'),
 'pink':((187,74,128),(254,168,204),'cloth'),
 'rose':((128,44,84),(222,99,150),'cloth'),
 'amber':((132,84,38),(217,166,91),'panel'),
 'amberedge':((85,48,29),(160,105,53),'braid'),
 'ivory':((177,169,150),(246,241,222),'panel'),
 'ivoryedge':((132,128,112),(215,205,182),'braid'),
 'ink':((35,40,52),(91,102,117),'panel'),
 'inkedge':((22,25,34),(65,73,84),'braid'),
 'bronze':((91,58,31),(161,113,67),'metal'),
 'navy':((21,41,79),(41,86,126),'cloth'),
 'ocean':((28,104,175),(69,177,223),'scales'),
 'oceanlight':((44,145,204),(116,213,238),'scales'),
 'water':((110,188,213),(196,240,239),'cloth'),
 'white':((199,219,218),(246,252,239),'cloth'),
 'black':((17,23,35),(42,49,60),'cloth'),
 'fox':((163,72,28),(245,156,70),'fur'),
 'foxdeep':((110,45,24),(193,99,39),'fur'),
 'foxcream':((181,154,107),(255,235,191),'fur'),
 'coral':((183,82,135),(250,162,200),'scales'),
 'gill':((125,44,99),(224,104,167),'scales'),
 'blush':((221,113,148),(254,192,209),'cloth'),
}
T=64;W=512;H=256;tiles={}
atlas=Image.new('RGBA',(W,H),(0,0,0,0))
for i,(name,(lo,hi,kind)) in enumerate(P.items()):
 x0=(i%8)*T;y0=(i//8)*T;tiles[name]=(x0,y0)
 y,x=np.mgrid[0:T,0:T]
 # Textures run edge-to-edge without gaps; fibres and woven rows remain readable when reduced.
 # Pixel-scale directional yarns: coarse enough to read on a player instead of noisy subpixel fibres.
 X=x//3; Y=y//3
 grain=((X*17+Y*11+X*Y*3+i*5)%13)/13
 if kind=='weave':
  wave=((X+Y)%2)*.19+(Y%5==1)*.19+(X%7==3)*.13
  t=.36+wave+(grain-.5)*.20
 elif kind=='panel':
  # radial seams are delicate stitched borders, with long straw fibre strokes
  t=.22+.47*np.sin(np.pi*x/(T-1))+.20*((X+2*Y)%5<1)+(grain-.5)*.17
  t-=.30*((x<4)|(x>59))
  t+=.12*((Y%6)==2)
 elif kind=='braid':
  t=.31+.34*((X+Y)%2)+.20*((X+Y)%4<1)+.1*grain
 elif kind=='scales':
  t=.40+.18*np.sin((x+y*2)/7)+.10*((x//4+y//3)%2)+.10*grain
 elif kind=='fur':
  t=.43+.20*np.sin((x*.19+y*.5))+.15*((x%5==2)&(y%4<2))+.12*grain
 elif kind=='metal':
  t=.34+.5*np.exp(-((y-20)/13)**2)+.16*((x%15)<3)
 elif kind=='seam':
  t=.38+.25*((x//5+y//5)%2)+.18*((y%16)<2)
 else:
  t=.54+.12*((y%7)==0)+.07*((x//3+y//3)%2)+.09*(grain-.5)
 rgb=np.array(lo)+np.clip(t,0,1)[...,None]*(np.array(hi)-lo)
 patch=np.concatenate([rgb,np.full((T,T,1),255)],axis=2).astype('uint8')
 atlas.paste(Image.fromarray(patch,'RGBA'),(x0,y0))
def uv(mat,u,v):
 x,y=tiles[mat];return ((x+1+u*61)/W,(y+1+v*61)/H)
def vec(x):return np.array(x,float)
def norm(x):
 l=np.linalg.norm(x);return x/l if l>1e-8 else np.array([0,-1.,0])
class Mesh:
 def __init__(self):self.q=[]
 def quad(self,points,mat,desired=None,coords=None):
  p=np.array(points,float); coords=coords or [(0,0),(1,0),(1,1),(0,1)]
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
   self.quad(ps,mat,desired,[(0,a),(1,a),(1,b),(0,b)])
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
def straw(wide=False):
 m=Mesh();n=24;rad=10.4 if wide else 9.5;rz=rad-.55;shape=3.0
 # crown is a gently beveled rounded square, with middle ribbon and stitched seams
 rings=[ring(4.65,4.35,-14.35,n,3.8),ring(5.05,4.72,-13.75,n,3.8),ring(5.12,4.83,-11.7,n,3.8),ring(5.24,4.95,-9.15,n,3.8)]
 m.close(rings[0],-14.4,'palestraw')
 m.connect(rings[0],rings[1],'palestraw','up');m.connect(rings[1],rings[2],'goldstraw');m.connect(rings[2],rings[3],'goldstraw')
 bandmat='indigo' if wide else 'scarlet'
 band1=ring(5.19,4.93,-11.6,n,3.8);band2=ring(5.34,5.08,-9.6,n,3.8)
 m.connect(band1,band2,bandmat)
 for y in [-11.55,-9.65]:
  a=ring(5.23,4.98,y,n,3.8);b=ring(5.26,5.01,y+.18,n,3.8);m.connect(a,b,'ribbontrim' if not wide else 'navy')
 # brim is a continuous angled ring with rounded edge, not stacked blocks
 brim=[ring(5.1,4.9,-9.35,n,shape),ring(rad*.76,rz*.76,-9.0,n,shape,.06),ring(rad,rz,-9.3 if wide else -8.85,n,shape,.16,.13),ring(rad+.08,rz+.08,-8.58,n,shape,.16,.13),ring(rad-.33,rz-.33,-8.30,n,shape,.14,.12)]
 m.connect(brim[0],brim[1],'palestraw','up');m.connect(brim[1],brim[2],'goldstraw','up')
 m.connect(brim[2],brim[3],'strawedge');m.connect(brim[3],brim[4],'strawedge')
 # Short staggered ends of the weave, selected by sector for a handcrafted silhouette.
 for k in range(n):
  a=brim[2][k];b=brim[2][(k+1)%n];outward=norm([(a[0]+b[0])/2,0,(a[2]+b[2])/2])
  for l in range(3):
   start=(l+.08)/3;stop=(l+.72)/3
   p0=a+(b-a)*start;p1=a+(b-a)*stop;length=.14+((k*7+l*3)%5)*.065
   q0=p0+outward*length+np.array([0,.09,0]);q1=p1+outward*length+np.array([0,.09,0])
   m.quad([p0,p1,q1,q0],'palestraw' if l==1 else 'goldstraw',[0,-1,0])
 inner=ring(4.55,4.4,-8.45,n,shape);m.connect(brim[4],inner,'understraw','down')
 # tiny side ornament and folded ribbon knot, unlike any existing reference artwork
 m.box(3.1,-11.25,-5.22,1.05,1.05,.32,'gold')
 m.box(3.33,-11.02,-5.56,.60,.59,.22,'rose' if not wide else 'cream')
 m.box(-4.52,-10.65,4.95,1.48,.67,.5,bandmat);m.box(-4.16,-10.19,5.07,.74,1.56,.38,bandmat)
 return m
def kasa(mat,edge):
 m=Mesh();n=20
 # Soft faceted cone: full sloping panels, thin rolled border, subtle alternating brim shape.
 rings=[ring(1.05,1.05,-17.35,n),ring(3.4,3.4,-15.88,n),ring(6.7,6.7,-13.05,n),ring(9.4,9.4,-10.15,n,2,.07),ring(10.55,10.55,-8.90,n,2,.15),ring(10.6,10.6,-8.55,n,2,.15),ring(10.25,10.25,-8.35,n,2,.14)]
 m.close(rings[0],-17.45,edge)
 for i in range(4):m.connect(rings[i],rings[i+1],mat,'up',(i/4,(i+1)/4))
 m.connect(rings[4],rings[5],edge);m.connect(rings[5],rings[6],edge)
 # Ten subtle raised binding ribs. Stitch geometry follows the sloped panels.
 for k in range(0,n,2):
  for i in range(4):
   p0=rings[i][k].copy();p1=rings[i+1][k].copy()
   p0[1]-=.065;p1[1]-=.065
   tx=norm([-(p0[2]+p1[2]),0,p0[0]+p1[0]])
   w0=.065+i*.022;w1=.085+i*.022
   m.quad([p0-tx*w0,p0+tx*w0,p1+tx*w1,p1-tx*w1],edge,[0,-1,0],[(.15,0),(.85,0),(.85,1),(.15,1)])
 inner=ring(4.35,4.35,-8.45,n,2.7);under='understraw' if mat=='amber' else edge
 m.connect(rings[6],inner,under,'down')
 # soft internal crown ring holds the hat at the top of the player head
 inside=ring(4.35,4.35,-9.45,n,2.7);m.connect(inner,inside,edge)
 # Overlapped cap and slender decorative band, custom embroidered copper/cream rivets
 cap=[ring(.6,.6,-17.85,n),ring(1.24,1.24,-17.42,n),ring(1.35,1.35,-16.97,n)]
 m.close(cap[0],-17.87,'bronze' if mat=='amber' else edge);m.connect(cap[0],cap[1],edge,'up');m.connect(cap[1],cap[2],edge)
 # Stitched chevrons around the outer crown (geometry follows slope).
 for i in range(0,n,2):
  t=2*PI*i/n+PI/n
  direction=np.array([math.cos(t),0,math.sin(t)]);tan=np.array([-math.sin(t),0,math.cos(t)])
  p=direction*8.15+np.array([0,-11.38,0])
  q=direction*8.65+np.array([0,-10.91,0])
  m.quad([p-tan*.28,p+tan*.28,q+tan*.18,q-tan*.18], 'bronze' if mat=='amber' else 'cream' if mat=='ink' else 'ivoryedge',[0,-1,0])
 return m
def ray():
 m=Mesh();n=16
 # Swept flattened body shaped across the head.
 r0=ring(2.4,2.8,-13.0,n,2.5);r1=ring(4.7,4.6,-11.9,n,2.5);r2=ring(5.2,4.7,-9.55,n,2.5);r3=ring(4.5,4.2,-8.35,n,2.5)
 m.close(r0,-13.05,'oceanlight');m.connect(r0,r1,'oceanlight','up');m.connect(r1,r2,'ocean');m.connect(r2,r3,'water');m.close(r3,-8.35,'white',False)
 for s in [-1,1]:
  # real tapered manta fins with swept tips and low-profile white underside
  points=np.array([[s*3.4,-10.8,-2.8],[s*7.7,-10.25,-3.0],[s*11.4,-10.8,-.4],[s*8.2,-9.1,3.7],[s*3.6,-9.4,2.8]])
  center=np.array([s*6.4,-10.72,.1]);below=points.copy();below[:,1]+=.52
  c2=center.copy();c2[1]+=.68
  for i in range(5):
   j=(i+1)%5;m.quad([center,points[i],points[j],points[j]],'oceanlight',[0,-1,0]);m.quad([c2,below[i],below[j],below[j]],'water',[0,1,0]);m.quad([points[i],points[j],below[j],below[i]],'ocean')
  # eyes and gentle cheek markings
  m.box(s*2.35-.59,-11.65,-4.75,1.18,1.11,.25,'black');m.box(s*2.35-.53,-11.62,-5.02,.37,.38,.16,'white')
  m.box(s*3.35-.43,-10.12,-4.64,.86,.27,.25,'water')
  # shape of little head fins such that they are curved back, not sticks.
  x=s*2.1
  m.quad([[x-.65,-12.1,-.8],[x+.65,-12.1,-.8],[x+.42,-14.45,.65],[x-.4,-14.1,.52]],'oceanlight',[0,0,-1])
  m.quad([[x-.65,-12.1,-.62],[x+.65,-12.1,-.62],[x+.42,-14.45,.83],[x-.4,-14.1,.70]],'ocean',[0,0,1])
 m.box(-.65,-10.0,-4.87,1.3,.32,.24,'navy')
 # tapered back fin
 m.quad([[-1.45,-10.45,4.1],[1.45,-10.45,4.1],[.48,-9.98,9.4],[-.48,-9.98,9.4]],'ocean',[0,-1,0])
 m.quad([[-1.45,-10.23,4.1],[1.45,-10.23,4.1],[.48,-9.76,9.4],[-.48,-9.76,9.4]],'water',[0,1,0])
 return m
def animal(fox=True):
 m=Mesh();n=16
 primary='fox' if fox else 'coral';secondary='foxdeep' if fox else 'gill';light='foxcream' if fox else 'blush'
 r0=ring(3.8,3.7,-13.65,n,4);r1=ring(4.75,4.55,-12.9,n,4);r2=ring(4.9,4.55,-8.75,n,4);r3=ring(4.55,4.3,-8.25,n,4)
 m.close(r0,-13.68,primary);m.connect(r0,r1,primary,'up');m.connect(r1,r2,primary);m.connect(r2,r3,light);m.close(r3,-8.25,light,False)
 for s in [-1,1]:
  x=s*2.4;m.box(x-.61,-11.74,-4.65,1.22,1.28,.25,'black');m.box(x-.55,-11.7,-4.91,.37,.37,.14,'cream')
  if fox:
   a=np.array([s*2.1,-12.95,-3]);b=np.array([s*4.5,-12.95,-3]);tip=np.array([s*3.7,-16.65,-2.3]);back=tip+[0,.25,1.55]
   m.quad([a,b,tip,tip],primary,[0,0,-1]);m.quad([a,b,back,back],secondary,[0,0,1]);m.quad([a,tip,back,a],primary);m.quad([b,tip,back,b],primary)
   c=(a+b+tip)/3;pa=c+(a-c)*.55;pb=c+(b-c)*.55;pt=c+(tip-c)*.55;m.quad([pa+[0,0,-.04],pb+[0,0,-.04],pt+[0,0,-.04],pt+[0,0,-.04]],'rose',[0,0,-1])
  else:
   # Three gills per side, shaped tapered fan blades with pale outer edge.
   for i in range(3):
    root=np.array([s*4.25,-12.4+i*1.35,-1.6]);tip=np.array([s*(7.65-i*.42),-14.2+i*2.12,-1.4])
    t1=root+[0,1.14,.6];t2=tip+[0,1.0,.65]
    m.quad([root,tip,t2,t1],secondary,[0,0,-1]);m.quad([root+[0,0,.20],tip+[0,0,.20],t2+[0,0,.20],t1+[0,0,.20]],light,[0,0,1]);m.box(tip[0]-.37,tip[1]-.12,tip[2]-.16,.74,.62,.46,light)
 if fox:
  m.box(-2.2,-10.42,-4.68,4.4,1.7,.91,light);m.box(-.65,-10.73,-5.82,1.3,.66,.29,'black')
 else:
  m.box(-1.6,-10.13,-4.71,3.2,.38,.25,'gill')
  for x in [-3.6,2.58]:m.box(x,-10.48,-4.70,1.02,.35,.17,'blush')
 return m
MODELS={'straw_hat':straw(),'sombrero':straw(True),'kasa_amber':kasa('amber','amberedge'),'kasa_ivory':kasa('ivory','ivoryedge'),'kasa_ink':kasa('ink','inkedge'),'azure_ray':ray(),'fox_hat':animal(),'axolotl_hat':animal(False)}
# Accurate software orthographic previews of the same polygons and UVs, on a neutral mannequin.
def preview(m,size=256,angle=.32):
 man=Mesh()
 # use bespoke neutral mannequin with subtle natural colors, no game-managed skin
 man.box(-4,-8,-4,8,8,8,'cream');man.box(-4.03,-8.02,-4.03,8.06,2.0,8.06,'ink')
 man.box(-4.04,-6.2,3.05,8.08,4.1,1.0,'ink')
 for x in [-4.02,3.39]:man.box(x,-6.1,-3.2,.63,3.6,7,'ink')
 for x in [-2.9,1.5]:
  man.box(x,-4.8,-4.10,1.45,1.02,.13,'white');man.box(x+.46,-4.8,-4.24,.84,1.02,.14,'black')
 man.box(-4,0,-2.15,8,6,4.3,'indigo');man.box(-1.1,0,-2.27,2.2,5.8,.22,'cream')
 for x in [-8.05,4.05]:man.box(x,.12,-2.15,4,5.6,4.3,'navy')
 fs=man.q+m.q;cam=norm([angle,-.22,-1]);right=norm(np.cross(cam,[0,1,0]));down=np.cross(right,cam)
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
   col=at[ty,tx].copy();light=.73+.27*max(0,normal@norm([-.35,-.85,-.5]));col[:,:,:3]=(col[:,:,:3]*light).astype('uint8')
   region=buf[ymin:ymax,xmin:xmax];region[valid]=col[valid];dst[valid]=z[valid]
 return Image.fromarray(buf,'RGBA')
for id,m in MODELS.items():
 m.emit(id)
 preview(m,256).resize((128,128),Image.Resampling.LANCZOS).save(A/'textures/gui/previews'/f'wear_{id}.png')
print(f'Generated {len(MODELS)} detailed mesh hats, {sum(len(m.q) for m in MODELS.values())} quads.')
# A larger gallery is optional and is never part of the mod asset paths.
if __name__=='__main__':
 out=Path(__file__).resolve().parents[1]/'hat-gallery.png'
 sheet=Image.new('RGB',(960,520),'#22152c');draw=ImageDraw.Draw(sheet)
 labels={'straw_hat':'Golden Straw','sombrero':'Sunwoven Hat','kasa_amber':'Amber Kasa','kasa_ivory':'Ivory Kasa','kasa_ink':'Ink Kasa','azure_ray':'Azure Ray','fox_hat':'Autumn Fox','axolotl_hat':'Coral Axolotl'}
 for i,(id,m) in enumerate(MODELS.items()):
  x=(i%4)*240;y=(i//4)*260
  tile=preview(m,220,.31);sheet.paste(tile,(x+10,y+5),tile);draw.text((x+10,y+234),labels[id],fill='#ffd2ec',stroke_width=0)
 sheet.save(out)
