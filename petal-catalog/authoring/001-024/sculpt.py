"""Editable cross-sectional sculptures. Orthographic front +Z, +Y up.
python sculpt.py --cache ./private --out ./models --baseline /path/to/2n-spatial-world [1 2 ...]
Requirements: numpy, scipy, contourpy, Pillow, librsvg2, libcairo2. Official SVGs are not redistributed.
The outline provides registration; thickness, profiles, cambers, secondary ribs and rear morphology are per-species authorship.
"""
import argparse, struct, io, json, hashlib, urllib.request, xml.etree.ElementTree as ET, math, copy
from pathlib import Path
import numpy as np
import contourpy
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from PIL import Image
from svg_raster import raster
P=argparse.ArgumentParser();P.add_argument('--cache',type=Path,default=Path('private'));P.add_argument('--out',type=Path,default=Path('models'));P.add_argument('--baseline',type=Path);P.add_argument('ids',nargs='*',type=int);args=P.parse_args()
C=args.cache;O=args.out;C.mkdir(exist_ok=True,parents=True);O.mkdir(exist_ok=True,parents=True)
NAMES='basic light rock square rose stinger iris wing missile grapes cactus faster bubble pollen dandelion beetle-egg antennae heavy yin-yang web honey leaf salt rice'.split()
OLD={3:('garden-petals','rock'),5:('companion-display','rose'),7:('companion-display','iris'),11:('companion-display','cactus'),22:('garden-petals','leaf')}
# (material, roughness, metallic, underside tint sRGB)
REC={
1:('ivory porcelain',.38,.04,'bcbfc2'),2:('white nacre',.29,.09,'c4c6c9'),4:('honey-yellow lacquer',.36,.08,'c7a950'),
6:('charcoal chitin',.41,.03,'322f31'),8:('pearly membrane',.45,.045,'d4d7da'),9:('graphite game token',.46,.10,'353538'),
10:('grape bloom',.43,.02,'9e61a9'),12:('pale citron nacre',.32,.04,'c4c59b'),13:('soap film',.12,.00,'ffffff'),
14:('yellow pollen exine',.66,.0,'d7b650'),15:('silk achene',.45,.01,'c3c3c2'),16:('ivory chorion',.48,.00,'d6c392'),
17:('black chitin',.39,.035,'242124'),18:('polished graphite',.32,.19,'363638'),19:('paired glazed stone',.29,.06,'767779'),
20:('tensioned silk',.52,.01,'c9ccce'),21:('amber honey',.24,.08,'d1a527'),23:('salt crystal',.40,.04,'d1d3d3'),24:('rice endosperm',.58,.0,'d5d1c6')}
NOTES={
1:'Broad porcelain bead, convex crown held in a raised collar; rounded weight-bearing foot with shallow central recess.',
2:'Pared-down lens: shallow convex white membrane, softly rolled edge and a concave/fluted underside.',
3:'2n existing faceted five-sided rock, pitched crown and rough asymmetric lower faces.',
4:'Cast square sigil: planar center, rolled corners and hefty bevel; shaped rear face with recessed rectangular well.',
5:'2n existing satin Rose; rounded center and soft concentric lip, not a literal rose blossom.',
6:'Small three-sided chitin tooth: angled keel concentrates from wide basal end into a single folded tip; ventral channel.',
7:'2n existing round iris: layered lilac bead and polished rim, native petal silhouette.',
8:'Curved crescent membrane: narrow arcing midline, thick proximal ridge, tips curl; alternating underside rib sweep.',
9:'Abstract tapered graphite game charm with three rounded ridges and fuller shoulder; decorative, no functional parts.',
10:'Four individually closed and editable berries, wrapping their backs independently; stalk-end dimples and separate depth offsets.',
11:'2n existing cactus with eight lobes, rolled shoulders, central green area and independent rear mass.',
12:'Lemon-ivory lightweight spinner bead: raised interior, low winding fluting on reverse and satin edge.',
13:'Closed rounded soap film; pale rim, domain-dependent translucency, a separate optically raised highlight and slight posterior meniscus.',
14:'Golden pollen grain: full round exine, sculpted small pits and subtle nonperiodic lobing on posterior.',
15:'A dark stalk/nutlet mounted below a round white downy cap; each separately closed, modeled joint, elongated ridges on stalk.',
16:'Ovoid beetle egg with shifted mass along its axis; impressed pores and shallow rounded attachment mark on underside.',
17:'Two separate tapered antennae: arced centerlines, swept tips, axial camber and subtle segment articulations.',
18:'Polished dark heavy ball with raised reflection patch following the outer curvature; shallow rear impact depression.',
19:'Two opposing glazed lobes share one rounded mineral disc; sigmoid contact groove is incised, not merely colored. Rear follows reversed flutes.',
20:'Five anchor points tension a continuous silk canopy. Center dips and five converging ribs remain visible underneath.',
21:'Rounded six-sided honey drop; swelling upper meniscus, asymmetrical sag and faint concentric flow ridges under the base.',
22:'2n existing asymmetric blade with compliant stem, S-camber and raised rib, from the same modeling family as Golden Leaf.',
23:'Angular opaque mineral grain, broad crystalline terraces and intersecting cleavage planes on front and back.',
24:'Curved rice grain with lenticular section, rounded tapered ends and a carved ventral crease following its bent long axis.'}
# Base half-thickness in units of each part’s widest XY diameter. Back and front are independent.
TH={1:(.38,.32),2:(.26,.19),4:(.15,.14),6:(.23,.18),8:(.13,.10),9:(.16,.15),10:(.40,.37),12:(.25,.18),13:(.46,.44),14:(.39,.35),15:(.32,.25),16:(.32,.31),17:(.075,.073),18:(.46,.43),19:(.21,.16),20:(.095,.073),21:(.32,.25),23:(.22,.22),24:(.18,.18)}
def linear(v):
 v=np.asarray(v);return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def get_source(i):
 f=C/f'{i}.svg'
 if not f.is_file():f.write_bytes(urllib.request.urlopen(f'https://florr.io/petals/{i}.svg',timeout=30).read())
 pin=Path(__file__).with_name('pins.json')
 if pin.is_file():assert hashlib.sha256(f.read_bytes()).hexdigest()==json.loads(pin.read_text())[str(i)],'Reference changed'
 root=ET.parse(f).getroot()
 assert root[-1].get('fill')=='#fff' and root[-2].get('stroke')=='#000' and root[-1].get('d')==root[-2].get('d')
 for el in list(root)[-2:]:root.remove(el)
 return root
def rgba(root,els,i,j):
 r=copy.deepcopy(root)
 for k,el in enumerate(list(r)):
  if k not in els:r.remove(el)
 return np.array(raster(r,C/f'{i}-part-{j}.png',880))
def mmask(a):return a[:,:,3]>(50 if np.max(a[:,:,3])<200 else 127)
def sample(f,x,y):return map_coordinates(f,[y,x],order=1,mode='nearest')
def relief(i,part,uu,vv,x,y,si,base,span,D,H,edge,light,front,angle):
 # Coordinates uu and vv are normalized axes of a moving cross section; edge is 1 at crown, 0 at silhouette.
 a=angle; r=np.hypot(x,y);cw=np.clip(edge*3.5,0,1);G=lambda u,s:np.exp(-(u/s)**2)
 t=uu;v=vv; z=np.zeros_like(t);mid=np.zeros_like(t)
 if i==1:
  z=.030*light*edge if front else .021*G(r-.61,.13)*edge-.029*G(r,.32)
 elif i==2:
  z=.022*light*edge if front else (-.067*G(r,.59)+.010*np.cos(7*a+2*r)*r*edge)
 elif i==4:
  z=.018*light*edge if front else -.036*G(np.maximum(abs(t),abs(v)),.64)*edge
 elif i==6:
  mid=.065*t+.025*t*t+.018*v*t; z=(.067*(1-abs(v))*(1-.32*t) if front else -.034*G(v+.11,.16))*(1-t*t)*edge
 elif i==8:
  mid=.11*t*t-.060*t+.043*v*(1-t*t)
  z=.036*G(v+.36,.29)*edge+.012*light*edge if front else .018*np.cos(4.8*np.pi*t+1.5*v)*edge*(1-t*t)
 elif i==9:
  mid=.055*t+.023*v*t;z=(.038*(1-abs(v))*(1+.48*t) if front else .025*(abs(v)-.5))*edge*(1-t*t)
 elif i==10:
  z=.018*light*edge if front else (-.062*G(r,.22)+.016*G(r-.22,.07))*(1+.15*np.cos(5*a))
 elif i==12:
  mid=.013*t*(1-v*v); z=.021*light*edge if front else .020*np.cos(6*a+3.0*r)*r*edge
 elif i==13:
  z=.006*H*edge if front else -.019*G(r,.46)*edge
 elif i==14:
  if front:z=.018*light*edge
  else:
   z=.009*np.cos(5*a+.5)*r*edge
   for px,py,rad in [(-.40,.30,.095),(.20,.59,.13),(.43,-.32,.13),(.07,.07,.12),(-.23,-.50,.11),(-.65,-.16,.095),(.61,.12,.079)]:z-=.034*G(np.hypot(x-px,y-py),rad)*edge
 elif i==15:
  mid=(-.045*t if part==0 else -.010*t)
  if part==0:z=(.018*np.cos(3*np.pi*v) if front else .016*(1-abs(v)))*edge*(1-t*t)
  else:z=.021*light*edge if front else -.041*G(r,.28)*edge+.013*np.cos(9*a)*r*edge
 elif i==16:
  mid=.036*t+.012*t*t;z=.009*light*edge if front else (-.036*G(np.hypot(x+.08,y+.31),.24)+.005*(np.cos(17*x+6*y)*np.cos(15*y-4*x))**5)*edge
 elif i==17:
  mid=.055*(1-t*t)-.044*t
  z=.006*np.cos(17*np.pi*t+.2*part)*edge*(1-t*t)
 elif i==18:
  z=(.010*H*edge if front else -.045*G(np.hypot(x-.11,y+.29),.34)*edge)
 elif i==19:
  z=((.034-.056*G(D,.078))*edge if front else (.017-.046*G(D,.11))*edge)
 elif i==20:
  mid=-.045*(1-np.minimum(1,r*r))+.026*np.cos(5*a-.5)*r*r
  z=.024*light*edge if front else .036*np.maximum(np.cos(5*a-1.0),0)**4*r*edge
 elif i==21:
  mid=.029*(1-v*v)*(1-t*t)-.025*t;z=.019*light*edge if front else .045*G(np.hypot(x+.13,y+.18),.46)*edge+.009*np.cos(15*r-1.1*y)*edge
 elif i==23:
  mid=.032*t-.018*v*t;z=((.039*np.minimum(.7,np.abs(v-.31*t))-.023*abs(t+.42*v)) if front else .047*np.abs(t-.34*v+.21)-.032*np.abs(v+.31*t))*edge
 elif i==24:
  mid=.049*(1-t*t)+.026*t-.015*v;z=.014*light*edge if front else -.069*G(v-.11*np.sin(2.5*t),.19)*(1-t*t)*edge
 return (mid+(base+z) if front else mid-(base+z))*span
def webmesh(a,glob,tag):
 # Silk is star-shaped, not x-monotone. Sweep its five anchors on concentric radial stations.
 m=mmask(a);y,x=np.where(m);x0,x1=x.min()-4,x.max()+4;y0,y1=y.min()-4,y.max()+4
 crop=a[y0:y1+1,x0:x1+1].copy();m=mmask(crop);h,w=m.shape
 ids=distance_transform_edt(~m,return_distances=False,return_indices=True);tex=crop[tuple(ids)];tex[:,:,3]=255
 path=max(contourpy.contour_generator(z=crop[:,:,3].astype(float)).lines(127.5),key=len)[:-1]
 cy,cx=np.where(m);o=np.array([cx.mean(),cy.mean()]);path=path-o;theta=np.arctan2(path[:,1],path[:,0]);order=theta.argsort()
 S,L=180,58;phi=np.arange(S)*2*np.pi/S;radii=np.interp(phi,theta[order],np.linalg.norm(path,axis=1)[order],period=2*np.pi);sp=max(w-8,h-8)
 px=[];py=[];z=[];lum=gaussian_filter((tex[:,:,0].astype(float)-207)/48,2.8)
 for k in range(L+1):
  u=-np.cos(k*np.pi/L);rs=np.sin(k*np.pi/L);A=phi if 0<k<L else np.zeros(1);R=rs*radii if 0<k<L else np.zeros(1)
  X=R*np.cos(A);Y=R*np.sin(A);X+=o[0];Y+=o[1]
  # Five suspension tips, concave center + convex rims; load-bearing rear spokes converge at anchor junctions.
  mid=-.063*(1-rs*rs)+.040*np.cos(5*A+1.04)*rs**3;edge=abs(u)**.86
  Z=mid+(.088+.019*sample(lum,X,Y))*edge if u>=0 else mid-(.075+.049*np.maximum(0,np.cos(5*A+1.04))**5*rs)*edge
  px.extend(X);py.extend(Y);z.extend(Z*sp)
 px=np.array(px);py=np.array(py);pos=np.stack((px+x0-glob[0],glob[1]-(py+y0),np.array(z)),1)*glob[2]
 uv=np.stack(((px+.5)/w,(py+.5)/h),1)
 def idx(k,s):return 0 if k==0 else 1+(L-1)*S if k==L else 1+(k-1)*S+s%S
 fs=[[],[]]
 for k in range(L):
  for s in range(S):
   b,c,d,e=idx(k,s),idx(k+1,s),idx(k+1,s+1),idx(k,s+1);f=fs[int(k<L//2)]
   if b!=e:f.append((b,d,e))
   if c!=d:f.append((b,c,d))
 T=np.concatenate(fs);tr=pos[T];vol=np.einsum('ij,ij->i',tr[:,0],np.cross(tr[:,1],tr[:,2])).sum()
 if vol<0:fs=[np.asarray(q)[:,::-1] for q in fs];T=np.concatenate(fs)
 n=np.zeros_like(pos);cr=np.cross(pos[T[:,1]]-pos[T[:,0]],pos[T[:,2]]-pos[T[:,0]])
 for q in T.T:np.add.at(n,q,cr)
 n/=np.maximum(1e-12,np.linalg.norm(n,axis=1))[:,None]
 return tag,pos,n,uv,fs,Image.fromarray(tex)
def partmesh(i,j,rgba_,glob,offset,tag):
 if i==20:return webmesh(rgba_,glob,tag)
 a=rgba_; m=mmask(a);ys,xs=np.where(m);x0,x1=xs.min(),xs.max();y0,y1=ys.min(),ys.max()
 crop=a[max(0,y0-4):y1+5,max(0,x0-4):x1+5].copy(); m=mmask(crop);h,w=m.shape
 # A pigment atlas, never an alpha-cut plane: entire body has watertight geometry, no mask dependence.
 ids=distance_transform_edt(~m,return_distances=False,return_indices=True)
 extended=crop[tuple(ids)]; tex=extended.copy()
 if i!=13:tex[:,:,3]=255
 else:
  # Geometric edge defines coverage. Do not bake raster antialias coverage a second time onto the transparent equator.
  film_edge=distance_transform_edt(m);tex[:,:,3]=np.where(film_edge<3,178,tex[:,:,3])
  tex[:,:,:3]=255
 aa=crop[:,:,3];outline=max(contourpy.contour_generator(z=aa.astype(float)).lines(88.5 if i==13 else 127.5),key=len)[:-1]
 # Use visual long axis for arched pieces and seed stalk. Circle / hexagon / web use horizontal section stations.
 crd=np.column_stack(np.where(m))[:,::-1];G=crd.mean(0)
 if i in [4,6,8,16,17,24] or (i==15 and j==0):
  _,ev=np.linalg.eigh(np.cov(crd.T));ax=ev[:,-1]
  if ax[0]<0:ax=-ax
 else:ax=np.array([1.,0.])
 ay=np.array([-ax[1],ax[0]]);rot=np.column_stack([ax,ay]);local=(outline-G)@rot; lx,ly=local.T
 left,right=lx.min(),lx.max();L=92 if i not in (10,17) else 72;S=96 if i not in (10,17) else 72
 us=-np.cos(np.arange(0,L+1)*np.pi/L); phi=np.arange(S)*2*np.pi/S
 st=(us*.5+.5)*(right-left)+left;xx=[];yy=[];uu=[];vv=[];ss=[];front=[]
 lf=np.roll(lx,-1);yf=np.roll(ly,-1)
 for k,X in enumerate(st):
  if k in [0,L]:
   aidx=np.argmin(lx) if k==0 else np.argmax(lx);Y=ly[aidx];xx+=[X];yy+=[Y];uu+=[us[k]];vv+=[0.];ss+=[0.];front+=[True];continue
  ok=((lx<=X)&(lf>X))|((lf<=X)&(lx>X));inter=np.sort(ly[ok]+(X-lx[ok])/(lf[ok]-lx[ok])*(yf[ok]-ly[ok]));assert len(inter)>=2
  if len(inter)>2 and np.max(inter[2::2]-inter[1:-1:2])>4.0:raise ValueError((i,'non-monotone cross section',X,inter))
  ylo,yhi=inter[0],inter[-1];V=np.cos(phi);Y=(ylo+yhi)/2+(yhi-ylo)/2*V
  xx.extend(np.repeat(X,S));yy.extend(Y);uu.extend(np.repeat(us[k],S));vv.extend(V);ss.extend(np.sin(phi));front.extend(np.arange(S)<=S//2)
 vu=np.column_stack([xx,yy])@rot.T+G;px,py=vu.T;u=np.array(uu);v=np.array(vv);sin=np.array(ss);fr=np.array(front);ed=np.abs(sin)*np.sqrt(np.maximum(0,1-u*u))
 sp=max(x1-x0+1,y1-y0+1);xr=(px-(w-1)*.5)/sp*2;yr=((h-1)*.5-py)/sp*2;ang=np.arctan2(yr,xr)
 lightmap=extended[:,:,:3].astype(float).mean(axis=2)
 raw=extended[:,:,3].astype(float) if i==13 else lightmap
 scales=(raw.max()-raw.min()) or 1
 lm=gaussian_filter((raw-raw.min())/scales,2.4)
 hmark=(raw>137)&(raw<157) if i==13 else (raw>150)
 H=sample(gaussian_filter(hmark.astype(float),6.5 if i in [13,18] else 2.8),px,py);light=sample(lm,px,py)
 field=extended[:,:,0]>134;D=np.zeros_like(px)
 if i==19:D=sample(distance_transform_edt(field)+distance_transform_edt(~field),px,py)/sp*2
 fth,bth=TH[i]
 if i==15 and j==0:fth,bth=.18,.15
 if i in [1,2,10,12,13,14,18]:
  # Round/oblate bead, convex all the way around the flank.
  area=ed
 elif i in [4,23]:
  # independent bevels around both axes give a broad plane with polished shoulders
  area=(np.maximum(0,1-np.abs(u)**(7 if i==4 else 4))**.43)*(1-np.minimum(1,abs(v))**(8 if i==4 else 4))**.44
 elif i==17:area=ed*(.90+.17*u)
 elif i in [6,9]:area=ed*(.82-.30*u)*(.8+.2*(1-abs(v)))
 elif i==8:area=ed*(.86+.30*v)
 elif i==16:area=ed*(1+.08*u)
 elif i==20:area=ed**.74
 elif i==21:area=ed**.71
 elif i==24:area=ed*(.95+.10*np.cos(u*2))
 else:area=ed
 z=np.zeros(len(px))
 for mode in [True,False]:
  idx=fr==mode
  vals=relief(i,j,u,v,xr,yr,sin,area*(fth if mode else bth),sp,D,H,ed,light,mode,ang)
  z[idx]=vals[idx]
 pos=np.stack((px+x0-4-glob[0],glob[1]-(py+y0-4),z+offset),1)*glob[2]
 # Triangles : orbit around moving cross section; welded equator and poles.
 def idx(k,kphi):return (0 if k==0 else (1+(L-1)*S if k==L else 1+(k-1)*S+(kphi%S)))
 faces=[[],[]]
 for k in range(L):
  for s in range(S):
   a0,b,c,d=idx(k,s),idx(k+1,s),idx(k+1,s+1),idx(k,s+1);ff=faces[0 if s<S//2 else 1]
   if a0!=d:ff.append((a0,c,d))
   if b!=c:ff.append((a0,b,c))
 # consistent outward winding (signed volume).
 allf=np.asarray(faces[0]+faces[1]);tri=pos[allf]
 if np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()<0:faces=[np.asarray(x)[:,::-1] for x in faces]
 T=np.concatenate(faces);n=np.zeros_like(pos);cp=np.cross(pos[T[:,1]]-pos[T[:,0]],pos[T[:,2]]-pos[T[:,0]])
 for aa in T.T:np.add.at(n,aa,cp)
 n/=np.maximum(1e-12,np.linalg.norm(n,axis=1))[:,None]
 uv=np.stack(((px+.5)/w,(py+.5)/h),1)
 return tag,pos,n,uv,faces,Image.fromarray(tex)
def save(i,parts,path):
 b=bytearray();j={'asset':{'version':'2.0','generator':'2n / parametric petal workshop'},'scene':0,'scenes':[{'nodes':list(range(len(parts)))}],'nodes':[],'meshes':[],'materials':[],'textures':[],'images':[],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],'accessors':[],'bufferViews':[]}
 def store(x,target=None):
  b.extend(b'\0'*(-len(b)%4));y={'buffer':0,'byteOffset':len(b),'byteLength':len(x)};b.extend(x)
  if target:y['target']=target
  j['bufferViews'].append(y);return len(j['bufferViews'])-1
 def acc(v,typ,dt,ct,idx=False,bounds=False):
  v=np.ascontiguousarray(v,dtype=dt)
  a={'bufferView':store(v.tobytes(),34963 if idx else 34962),'componentType':ct,'count':len(v),'type':typ}
  if bounds:a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
  j['accessors'].append(a);return len(j['accessors'])-1
 material,rough,metal,rb=REC[i]
 for z,(tag,p,n,uv,tr,im) in enumerate(parts):
  att={'POSITION':acc(p,'VEC3','<f4',5126,bounds=True),'NORMAL':acc(n,'VEC3','<f4',5126),'TEXCOORD_0':acc(uv,'VEC2','<f4',5126)}
  f=io.BytesIO();im.save(f,format='PNG',compress_level=3);j['images'].append({'bufferView':store(f.getvalue()),'mimeType':'image/png'});j['textures'].append({'source':z,'sampler':0})
  mats=[]
  for side in range(2):
   pbr={'metallicFactor':metal,'roughnessFactor':rough+(.07 if side else 0.)}
   if side:
    color=rb if i!=15 or z!=0 else '322f32'
    pbr['baseColorFactor']=[*linear(np.array(list(bytes.fromhex(color)))/255).tolist(),(.35 if i==13 else 1)]
   else:pbr['baseColorTexture']={'index':z}
   if i==19 and side:
    pbr['baseColorTexture']={'index':z};pbr['baseColorFactor']=[.82,.83,.84,1.]
   ma={'name':material+(' · face' if not side else ' · reverse'),'pbrMetallicRoughness':pbr}
   if i==13:
    ma['alphaMode']='BLEND'
    if side:
     # Rear film has a second smooth meniscus, joining the actual edge at the same optical density as the face.
     hh,ww=np.asarray(im).shape[:2];yy,xx=np.mgrid[:hh,:ww];rr=np.hypot((xx-(ww-1)/2)/((ww-8)/2),(yy-(hh-1)/2)/((hh-8)/2));q=np.clip((rr-.65)/.32,0,1);q=q*q*(3-2*q);rear=np.full((hh,ww,4),255,'u1');rear[:,:,3]=np.rint(89+89*q)
     f2=io.BytesIO();Image.fromarray(rear).save(f2,format='PNG',compress_level=3);j['images'].append({'bufferView':store(f2.getvalue()),'mimeType':'image/png'});j['textures'].append({'source':len(j['images'])-1,'sampler':0})
     pbr['baseColorTexture']={'index':len(j['textures'])-1};pbr['baseColorFactor']=[1,1,1,1];pbr['roughnessFactor']=rough
   j['materials'].append(ma);mats.append(len(j['materials'])-1)
  j['nodes'].append({'name':tag,'mesh':z});j['meshes'].append({'name':tag,'primitives':[{'attributes':att,'indices':acc(np.asarray(tr[k]).reshape(-1),'SCALAR','<u2',5123,idx=True),'material':mats[k]} for k in range(2)]})
 b.extend(b'\0'*(-len(b)%4));j['buffers']=[{'byteLength':len(b)}];s=json.dumps(j,separators=(',',':')).encode();s+=b' '*(-len(s)%4);path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(b),len(s),b'JSON')+s+struct.pack('<I4s',len(b),b'BIN\0')+b)
def build(i):
 key=NAMES[i-1];path=O/f'{i:03}-{key}.glb'
 root=get_source(i)
 if i in OLD:
  import shutil
  d,k=OLD[i];assert args.baseline; src=args.baseline/'public/assets'/d/(k+'.glb');shutil.copyfile(src,path);return
 full=rgba(root,list(range(len(root))),i,'full');ys,xs=np.where(mmask(full));ex=max(np.ptp(xs),np.ptp(ys))
 glob=[(xs.min()+xs.max())/2,(ys.min()+ys.max())/2,2/ex]
 groups=[(list(range(len(root))),0,key)]
 if i==10:groups=[([2*j,2*j+1],(j-1.5)*.13*ex,['east berry','south berry','west berry','crown berry'][j]) for j in range(4)]
 if i==15:groups=[([0],-.16*ex,'dark seed awn'),([1,2],0,'white seed head')]
 if i==17:groups=[([0],0,'left feeler'),([1],0,'right feeler')]
 parts=[partmesh(i,j,rgba(root,els,i,j) if len(groups)>1 else full,glob,off,tag) for j,(els,off,tag) in enumerate(groups)]
 save(i,parts,path)
if __name__=='__main__':
 for i in args.ids or list(range(1,25)):
  try:build(i);print(i,NAMES[i-1],'built',flush=True)
  except Exception as e:import traceback;traceback.print_exc()
