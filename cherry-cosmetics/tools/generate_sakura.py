"""Generate original voxel models, UV atlases and 3D-rendered catalogue previews.
Run from the project directory with Python 3, Pillow and numpy. No downloaded art."""
from pathlib import Path
from math import sin,cos,radians,ceil
import json, random
import numpy as np
from PIL import Image, ImageDraw
A=Path(__file__).resolve().parents[1]/'src/main/resources/assets/cherrycosmetics'
MODELS={}
M={
 'straw':((211,161,65),(246,206,113),(171,116,43)), 'straw_light':((228,178,77),(255,222,128),(194,137,51)),
 'rim':((171,115,45),(215,166,78),(125,82,32)), 'red':((159,36,55),(212,55,72),(112,20,45)),
 'gold':((219,160,52),(255,221,119),(155,99,30)), 'gold_dark':((159,100,31),(216,153,51),(106,62,20)),
 'linen':((223,217,200),(255,248,231),(178,174,166)), 'white_rib':((160,158,151),(216,211,197),(116,112,110)),
 'charcoal':((44,47,56),(73,78,87),(26,28,37)), 'black_rib':((22,25,33),(49,53,64),(12,14,19)),
 'wood':((97,61,37),(136,88,49),(67,42,30)), 'brown':((169,116,67),(210,157,98),(125,77,43)),
 'blue':((42,142,201),(80,185,234),(27,96,164)), 'blue_dark':((28,93,159),(50,137,197),(18,63,118)),
 'water':((128,215,223),(191,244,241),(85,173,201)), 'navy':((25,34,58),(43,61,88),(15,21,35)),
 'pink':((215,112,164),(255,175,209),(169,73,125)), 'pink_dark':((170,63,114),(219,102,150),(119,41,88)),
 'cream':((239,225,199),(255,249,230),(202,182,155)), 'ink':((43,30,44),(76,51,60),(19,18,30)),
 'fox':((216,118,52),(247,159,83),(165,73,34)), 'green':((94,139,52),(136,181,70),(55,95,32)),
 'bamboo_node':((170,184,76),(206,216,113),(113,142,48)), 'leaf':((72,142,92),(111,179,114),(44,98,66)),
 'violet':((88,54,143),(137,94,189),(55,32,104)), 'silver':((153,171,191),(224,236,245),(99,113,139)),
 'glint':((245,250,255),(255,255,255),(214,239,250)), 'glass':((159,211,224),(205,239,246),(112,170,192)),
 'cyan':((52,178,204),(100,220,232),(35,113,150)), 'coral':((217,70,83),(244,116,119),(154,38,57)),
 'skin':((172,126,107),(203,155,128),(132,90,81)), 'hair':((48,36,49),(67,51,63),(32,25,38)),
 'jacket':((56,44,73),(75,58,98),(39,29,53)), 'shirt':((191,168,181),(227,203,213),(143,121,147)),
}
def model(id,name,slot,sakura=False):
 b=[]; MODELS[id]={'id':id,'name':name,'slot':slot,'sakura':sakura,'boxes':b}; return b
def box(b,xyz,sz,mat,pivot=None,rot=None,alpha=255):
 d={'from_':list(xyz),'size':list(sz),'mat':mat,'alpha':alpha}
 if pivot is not None:d['pivot']=list(pivot)
 if rot is not None:d['rotation']=list(rot)
 b.append(d)
def disk(b,y,h,rad,mat):
 # Bevelled, filled octagonal section with no edge protruding beyond radius.
 edge=rad*0.52
 box(b,(-rad,y,-edge),(rad*2,h,edge*2),mat)
 for side in (-1,1):
  z=-rad if side<0 else edge
  box(b,(-edge,y,z),(edge*2,h,rad-edge),mat)
  for sx in (-1,1):
   # Small bevelled corner steps are intentionally pixel-shaped.
   xx=-rad if sx<0 else edge
   zz=-rad if side<0 else edge
   box(b,(xx+(0.27*rad if sx<0 else 0),y,zz+(0.27*rad if side<0 else 0)),(rad*0.21,h,rad*0.21),mat)
def straw(id,name,band='red',rad=10.4):
 b=model(id,name,'head',True)
 disk(b,-9.6,.8,rad,'rim')
 disk(b,-10.05,.5,rad-.35,'straw')
 disk(b,-10.5,.5,rad-1.0,'straw_light')
 disk(b,-14.5,4.2,5.25,'straw')
 disk(b,-15.0,.6,4.7,'straw_light')
 disk(b,-12.1,1.9,5.43,band)
 # clasp and two tiny woven tassels: distinct original detail
 box(b,(2.3,-11.8,-5.58),(1.6,1.25,.25),'gold')
 box(b,(2.7,-11.55,-5.85),(.8,.65,.25),'red')
 for sx in (-1,1):
  for z in (-4.2,0,4.2):
   box(b,(sx*(rad-.5)-.35,-9.8,z),(.7,.5,1.4),'straw_light')
 return b
straw('straw_hat','Golden Straw')
straw('sombrero','Sunwoven Hat','violet',11.3)
def kasa(id,name,pal,rib):
 b=model(id,name,'head',True)
 for i in range(7):
  rad=11.4-i*1.35
  disk(b,-9.25-i*1.25,1.29,rad,pal)
 # diagonal surface ribs from the peak to the outer edge (radial symmetry).
 for yaw in range(0,360,45):
  box(b,(-.37,-.20,0),(.74,.50,14.35),rib,(0,-18.95,0),(-39,yaw,0))
 disk(b,-19.2,1.3,1.6,rib)
 disk(b,-17.95,1.3,2.4,pal)
 # dark underside tie
 box(b,(-4.8,-8.6,-.6),(.6,1.1,1.2),rib);box(b,(4.2,-8.6,-.6),(.6,1.1,1.2),rib)
 return b
kasa('kasa_amber','Amber Kasa','brown','wood')
kasa('kasa_ivory','Ivory Kasa','linen','white_rib')
kasa('kasa_ink','Ink Kasa','charcoal','black_rib')
b=model('azure_ray','Azure Ray','head')
box(b,(-4.9,-12,-4.5),(9.8,3.8,9),'blue')
box(b,(-4.6,-12.7,-3.7),(9.2,.9,7.4),'blue_dark')
box(b,(-4.6,-8.8,-4.55),(9.2,.65,9.1),'water')
for side in [-1,1]:
 for i,(w,h,d,z) in enumerate([(3.2,1.7,7,-3.6),(2.7,1.25,5.4,-3.1),(2.4,.74,3.6,-2.5)]):
  x=side*(4.4+sum([3.2,2.7][:i]))-(w if side<0 else 0)
  box(b,(x,-10.4+i*.58,z),(w,h,d),'blue' if i<2 else 'water')
  box(b,(x,-8.9+i*.50,z+.25),(w,.65,d-.5),'water')
 x=side*2.7
 box(b,(x-.7,-15.3,-1.7),(1.4,3.3,1.5),'blue_dark',None,None)
 box(b,(x-.8,-15.7,-1.8),(1.6,1.25,1.6),'blue')
 box(b,(x-.64,-11.4,-4.72),(1.28,1.45,.35),'navy')
 box(b,(x-.5,-11.4,-4.96),(.42,.42,.18),'glint')
box(b,(-1,-9.1,-4.8),(2,.38,.35),'navy')
box(b,(-1.3,-10.9,4.4),(2.6,.7,4.4),'blue_dark')
box(b,(-.7,-10.8,8.35),(1.4,.65,3),'water')
# octagonal monocle: connected bars with real transparent pane and chain
b=model('monocle','Royal Monocle','face')
cx,cy=2,-3.9
for ang in range(0,360,45):
 th=radians(ang); x=cx+1.79*cos(th);y=cy+1.79*sin(th)
 box(b,(-.24,-.80,-.22),(.48,1.60,.55),'gold',(x,y,-4.88),(0,0,ang))
box(b,(cx-1.49,cy-1.49,-4.73),(2.98,2.98,.12),'glass',alpha=80)
box(b,(cx-1.02,cy-1.16,-4.88),(.38,.85,.15),'glint',alpha=200)
box(b,(3.83,-3.3,-4.9),(.55,.65,.55),'gold_dark')
for i in range(7):
 x=4.05+.14*sin(i*.8); y=-2.72+i*.58
 box(b,(x-.17,y,-4.68+i*.08),(.34,.48,.34),'gold' if i%2==0 else 'gold_dark')
box(b,(3.92,1.28,-4.06),(.57,.4,.55),'gold')
b=model('glasses_3d','Cinema Glasses','face')
for cx,mat in [(-2.2,'coral'),(2.2,'cyan')]:
 box(b,(cx-1.65,-5.15,-4.9),(3.3,.45,.6),'cream')
 box(b,(cx-1.65,-2.9,-4.9),(3.3,.45,.6),'cream')
 for x in [cx-1.65,cx+1.2]:box(b,(x,-4.7,-4.9),(.45,1.8,.6),'cream')
 box(b,(cx-1.2,-4.7,-4.66),(2.4,1.8,.19),mat,alpha=170)
box(b,(-.6,-4.25,-4.9),(1.2,.55,.55),'cream')
for x in [-4.25,3.8]:box(b,(x,-4.25,-4.2),(.45,.55,6.1),'cream')
b=model('axolotl_hat','Coral Axolotl','head')
box(b,(-4.7,-12.9,-4.4),(9.4,4.4,8.8),'pink')
box(b,(-4.4,-13.3,-4.0),(8.8,.6,8),'cream')
for side in [-1,1]:
 for i in range(3):
  box(b,(0 if side>0 else -2.6,-.45,-.55),(2.6,.90,1.1),'pink_dark',(side*4.5,-11.7+i*1.35,-1.1),(0,0,side*(15-i*12)))
  e=side*2.65
  box(b,(e-.54,-11.7,-4.53),(1.08,1.05,.24),'ink')
box(b,(-1.55,-9.98,-4.58),(3.1,.42,.25),'pink_dark')
b=model('fox_hat','Autumn Fox','head',True)
box(b,(-4.7,-13.0,-4.5),(9.4,4.5,9),'fox')
for x in [-4.4,1.6]:
 box(b,(x,-15.5,-3.0),(2.8,2.7,2.3),'fox')
 box(b,(x+.55,-15,-3.15),(1.7,1.9,.35),'ink')
for x in [-3.45,2.35]:box(b,(x,-11.7,-4.63),(1.1,1.15,.22),'ink')
box(b,(-3.3,-10.4,-4.75),(6.6,1.45,.9),'cream')
box(b,(-.7,-10.85,-5.2),(1.4,.68,.45),'ink')
b=model('kitsune_mask','Kitsune Mask','face',True)
box(b,(-4.05,-6.8,-5.15),(8.1,5.9,.64),'cream')
for side in [-1,1]:
 x=side*3.1
 box(b,(x-.91,-8.85,-5.14),(1.82,2.3,.65),'cream')
 box(b,(x-.46,-8.36,-5.91),(.92,1.65,.25),'red')
 box(b,(side*2.1-.94,-5.25,-5.96),(1.88,.75,.22),'ink',None,None)
 box(b,(side*2.5-.72,-3.8,-5.95),(1.44,.45,.24),'red')
 box(b,(side*2.8-.48,-3.0,-5.95),(.96,.40,.22),'red')
box(b,(-1.4,-3.05,-5.98),(2.8,1.6,.75),'cream')
box(b,(-.61,-3.27,-6.81),(1.22,.54,.24),'ink')
box(b,(-.65,-6.52,-5.98),(1.3,.7,.25),'red')
b=model('sakura_pin','Sakura Pin','head',True)
for i in range(5):
 th=radians(i*72)
 box(b,(-.82,-.66,-.3),(1.64,1.32,.65),'pink',(3.7+1.3*cos(th),-6.9+1.3*sin(th),-4.45),(0,0,i*72))
box(b,(3.15,-7.43,-5.15),(1.1,1.1,.5),'gold')
box(b,(3.7,-4.7,-4.38),(.39,2.3,.44),'gold_dark')
box(b,(3.45,-3.4,-4.7),(.82,1.05,.7),'pink_dark')
b=model('oni_mask','Ember Oni','face',True)
box(b,(-4.1,-6.7,-5.0),(8.2,5.8,.75),'red')
for x in [-3.7,2.3]:
 box(b,(x,-9.2,-4.95),(1.4,2.6,.85),'gold')
 box(b,(x+.22,-9.85,-4.95),(.96,.85,.82),'gold_dark')
for x in [-3.25,1.2]:
 box(b,(x,-5.25,-5.96),(2.05,.82,.22),'ink')
 box(b,(x+.25,-5.09,-6.2),(1.55,.42,.22),'gold')
box(b,(-1.5,-3.7,-5.9),(3,1.15,.9),'red')
box(b,(-2.5,-2.45,-5.95),(5,1.1,.35),'ink')
for x in [-2.05,1.18]:box(b,(x,-3.0,-6.4),(.85,1.4,.55),'cream')
b=model('bamboo_staff','Bamboo Staff','back',True)
pivot=(0,5.5,4.1);rot=(0,0,-38)
for i in range(6):
 y=-13+i*4.3
 box(b,(-.75,y,-.75),(1.5,4.22,1.5),'green',pivot,rot)
 box(b,(-.92,y,-.92),(1.84,.56,1.84),'bamboo_node',pivot,rot)
box(b,(-.95,-13.7,-.95),(1.9,.72,1.9),'gold_dark',pivot,rot)
box(b,(-.95,12.7,-.95),(1.9,.72,1.9),'gold_dark',pivot,rot)
for i in range(3):
 box(b,(-.29,-1.75,-.38),(.58,3.5,.76),'leaf',(4.2+i*.45,-3.3-i*1.3,4.5),(0,0,40+i*20))
# back plate secures staff to jacket
box(b,(-3.7,3.5,2.2),(7.4,1.2,.55),'wood')
b=model('sakura_fan','Sakura Fan','back',True)
for i in range(-4,5):
 box(b,(-.61,-9,0),(1.22,9,.65),'pink' if i%2 else 'pink_dark',(0,6.5,3.35),(0,0,i*13))
 box(b,(-.15,-8.8,.67),(.3,8.8,.25),'gold_dark',(0,6.5,3.35),(0,0,i*13))
box(b,(-1,5.5,3.1),(2,2.2,1.05),'gold')
b=model('paper_lantern','Paper Lantern','back',True)
box(b,(-.65,-3.5,3.0),(1.3,4.5,1.3),'wood')
box(b,(-2.8,.4,3.3),(5.6,6.9,5.6),'pink')
box(b,(-3.1,.2,3.0),(6.2,.6,6.2),'wood')
box(b,(-3.1,6.8,3.0),(6.2,.66,6.2),'wood')
for x in [-2.9,2.5]:box(b,(x,1.0,3.08),(.4,5.8,.45),'gold_dark')
box(b,(-.8,7.4,5.7),(1.6,1.4,1.6),'red')
box(b,(-.4,8.7,6.1),(.8,2.1,.8),'gold')
# Texture atlas, with unique net for every modeled primitive and deterministic pixels.
def material(mat,x,y,side,alpha):
 colors=M[mat]; mode=mat in ('straw','straw_light','rim','brown','linen','charcoal')
 t=(x*13+y*7+(x*y*3)+side*11)%23
 idx=1 if (x+y*2)%5==0 and mode else (2 if t<4 else 1 if t>19 else 0)
 rgb=colors[idx]
 if mode:
  # Lower-contrast weave: long warp and short weft strokes instead of noisy pixels.
  base=np.array(colors[0]); tint=np.array(colors[idx])
  rgb=tuple(int(c) for c in np.clip(base*.65+tint*.35+((x*5+y*3)%7-3),0,255))
 return (*rgb,alpha)
def pack(boxes):
 W=256;x=y=2;row=0
 img=Image.new('RGBA',(W,512)); pix=img.load(); out=[]
 for b in boxes:
  w,h,d=map(float,b['size']); wi,hi,di=map(ceil,(w,h,d)); aw=2*(wi+di)+2; ah=hi+di+2
  if x+aw>=W: x=2;y+=row;row=0
  assert y+ah<512
  for yy in range(ah):
   for xx in range(aw):pix[x+xx,y+yy]=material(b['mat'],xx,yy,0,b['alpha'])
  u,v=x,y; b['uv']=[u,v]
  out.append({k:v for k,v in b.items() if k not in ('mat','alpha')})
  x+=aw+2;row=max(row,ah+2)
 height=64
 while height<y+row:height*=2
 return img.crop((0,0,W,height)),out
# Orthographic 3D rendering: rasterize each actual textured face with a depth buffer.
def R(angles):
 a,b,c=map(radians,angles);rx=np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
 ry=np.array([[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]])
 rz=np.array([[cos(c),-sin(c),0],[sin(c),cos(c),0],[0,0,1]])
 return rz@ry@rx
def faces(b,atlas=None):
 x,y,z=b['from_'];w,h,d=b['size'];u,v=b.get('uv',(0,0)); pts=np.array([[x,y,z],[x+w,y,z],[x+w,y+h,z],[x,y+h,z],[x,y,z+d],[x+w,y,z+d],[x+w,y+h,z+d],[x,y+h,z+d]])
 pts=pts@R(b.get('rotation',(0,0,0))).T+np.array(b.get('pivot',(0,0,0)))
 # vertices run top-left, top-right, bottom-right, bottom-left in each texture face.
 desc=[([0,1,2,3],(u+d,v+d,w,h),(0,0,-1)),([5,4,7,6],(u+2*d+w,v+d,w,h),(0,0,1)),([4,0,3,7],(u,v+d,d,h),(-1,0,0)),([1,5,6,2],(u+d+w,v+d,d,h),(1,0,0)),([4,5,1,0],(u+d,v,w,d),(0,-1,0)),([3,2,6,7],(u+d+w,v,w,d),(0,1,0))]
 for ind,uv,n in desc:
  yield (pts[ind],uv,np.array(n)@R(b.get('rotation',(0,0,0))).T,b,atlas)
def mannequin(back):
 b=[]
 box(b,(-4,-8,-4),(8,8,8),'skin'); box(b,(-4.08,-8.1,-4.05),(8.16,2.1,8.12),'hair')
 box(b,(-4.08,-6.2,2.8),(8.16,4.2,1.3),'hair')
 for x in [-4.08,3.18]:box(b,(x,-6.4,-3.6),(.9,4.1,7.4),'hair')
 for x in [-2.9,1.55]:
  box(b,(x,-4.9,-4.08),(1.45,1.2,.12),'glint')
  box(b,(x+.45,-4.9,-4.20),(.88,1.2,.13),'ink')
 box(b,(-4,.05,-2.2),(8,12 if back else 5.4,4.4),'jacket')
 box(b,(-1.5,.05,-2.3),(3,5.2,.21),'shirt')
 for x in [-8.05,4.05]:box(b,(x,.15,-2.2),(4,12 if back else 5.1,4.4),'jacket')
 if back:
  box(b,(-4.1,12,-2.1),(4,6,4.2),'navy');box(b,(.1,12,-2.1),(4,6,4.2),'navy')
 return b
def preview(boxes,tex,back):
 cam=np.array([.27,-.2,1.0 if back else -1.0]);cam/=np.linalg.norm(cam)
 right=np.cross(cam,[0,1,0]);right/=np.linalg.norm(right);down=np.cross(right,cam)
 fs=[f for b in mannequin(back) for f in faces(b)]+[f for b in boxes for f in faces(b,tex)]
 def projected(p):return np.stack((p@right,p@down),axis=-1)
 xy=np.concatenate([projected(f[0]) for f in fs]);lo=xy.min(0);hi=xy.max(0);scale=112/max(hi-lo);center=(lo+hi)/2
 S=128; buff=np.zeros((S,S,4),dtype=np.float64);db=np.full((S,S),-1e9)
 for ps,uv,n,b,tex in sorted(fs,key=lambda f: f[3]['alpha']<255):
  if n@cam<.001:continue
  pp=(projected(ps)-center)*scale+S/2
  A=np.stack((pp[1]-pp[0],pp[3]-pp[0]),axis=-1)
  if abs(np.linalg.det(A))<1e-5:continue
  x0,y0=np.maximum(0,np.floor(pp.min(0))).astype(int);x1,y1=np.minimum(S,np.ceil(pp.max(0))).astype(int)
  if x1<=x0 or y1<=y0:continue
  yy,xx=np.mgrid[y0:y1,x0:x1];coords=np.stack((xx+.5-pp[0,0],yy+.5-pp[0,1]),axis=-1)@np.linalg.inv(A).T
  U,V=coords[:,:,0],coords[:,:,1]
  dep=ps@cam;z=dep[0]+U*(dep[1]-dep[0])+V*(dep[3]-dep[0])
  dst=db[y0:y1,x0:x1];valid=(U>=0)&(V>=0)&(U<1)&(V<1)&(z>=dst-1e-5)
  if not valid.any():continue
  if tex is not None:
   u,v,w,h=uv; tx=np.clip((u+U*w).astype(int),0,tex.width-1);ty=np.clip((v+V*h).astype(int),0,tex.height-1)
   color=np.asarray(tex)[ty,tx].astype(float)
  else:
   color=np.zeros((*U.shape,4));color[:]=(*M[b['mat']][0],255)
  light=np.array([-.22,-.78,-.60]);light/=np.linalg.norm(light)
  shade=.70+.30*max(0,n@light);color[:,:,:3]*=shade
  # alpha blend glasses after opaque geometry
  region=buff[y0:y1,x0:x1];al=color[:,:,3:4]/255
  changed=color.copy();changed[:,:,:3]=color[:,:,:3]*al+region[:,:,:3]*(1-al)
  changed[:,:,3]=color[:,:,3]+region[:,:,3]*(1-al[:,:,0])
  region[valid]=changed[valid];opaque=valid&(color[:,:,3]>244);dst[opaque]=z[opaque]
 return Image.fromarray(np.uint8(np.clip(buff,0,255)),'RGBA')
entries=[]
for id,m in MODELS.items():
 if m['slot']=='head' and id!='sakura_pin':
  for b in m['boxes']:
   key='pivot' if 'pivot' in b else 'from_'
   b[key][1]=round(b[key][1]+.45,4)
 tex,cuboids=pack(m['boxes'])
 (A/'wearables'/f'{id}.json').write_text(json.dumps({'texture_size':list(tex.size),'cuboids':cuboids},indent=2)+'\n')
 tex.save(A/'textures/wearables'/f'{id}.png')
 preview(m['boxes'],tex,m['slot']=='back').save(A/'textures/gui/previews'/f'wear_{id}.png')
 entries.append({k:m[k] for k in ('id','name','slot','sakura')})
(A/'wearables.json').write_text(json.dumps({'wearables':entries},indent=2)+'\n')
print(f'Generated {len(entries)} original models, atlases and model previews.')
