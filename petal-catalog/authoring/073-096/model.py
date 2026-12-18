"""Build editable, indexed shells; all coordinates are author's units, canonical front +Z.
Requires numpy/scipy/contourpy/shapely/triangle/PIL plus librsvg and cairo. SVG refs are not distributed."""
import os,sys,io,math,copy,json,struct,hashlib
from pathlib import Path
import numpy as np, contourpy, triangle, shapely
from shapely.geometry import Polygon,Point
from PIL import Image,ImageColor
from scipy import ndimage as nd
from xml.etree import ElementTree as E
from ras import raster
N=768
names='shovel coin chip card moon privet glass corruption orb blueberries magic-cotton magic-stinger magic-leaf magic-cactus magic-eye magic-missile magic-stick coral magic-bubble nazar mimic fragment mecha-missile wax'.split()
# component: named part, path indices or full, depth family, peak front, peak back, center offset, reverse color.
sp={
73:[('lacquered ash haft',[0,1],'shaft',.116,.125,0,'82632c'),('forged scoop',[2,3],'scoop',.138,.196,.014,'565759'),('iron grip end',[4,5],'shaft',.12,.125,.016,'505155')],
74:[('struck coin with raised G',None,'coin',.082,.072,0,'d5a334')],
75:[('edge-spotted ceramic chip',None,'chip',.075,.07,0,'e4e7ea')],
76:[('printed and gently flexed playing card',None,'card',.016,.011,0,'e3e5e6')],
77:[('impact-pocked lunar sphere',None,'moon',.498,.487,0,'828285')],
78:[('deep purple privet drupe',None,'fruit',.463,.467,0,'45264a')],
80:[('pierced smoky skull',None,'skull',.258,.177,0,'000000')],
81:[('polished arcane sphere',None,'orb',.497,.497,0,'42e3f5')],
82:[('east blueberry',[0,1],'berry',.242,.238,-.081,'42daee'),('south blueberry',[2,3],'berry',.242,.234,0,'41deed'),('west blueberry',[4,5],'berry',.239,.245,.03,'42dced'),('north blueberry',[6,7],'berry',.246,.243,.114,'42e3f5')],
83:[('undulating cotton boll',None,'cotton',.335,.285,0,'46dceb')],
84:[('trihedral stinger',None,'spike',.233,.185,0,'35c9d8')],
85:[('cambered leaf and curved midrib',None,'leaf',.148,.065,0,'38ccd8')],
86:[('eight-ribbed cactus with central crown',None,'cactus',.276,.262,0,'45d8e4')],
87:[('faceted ocular mount and lens',None,'eye',.232,.192,0,'38d0de')],
88:[('tapered magic dart',None,'dart',.186,.151,0,'42e3f5')],
89:[('forked arcane twig',None,'twig',.105,.109,0,'42d6e3')],
90:[('three-branched coral',None,'coral',.144,.128,0,'a992d1')],
91:[('translucent bubble membrane',None,'bubble',.497,.495,0,'42e3f5')],
92:[('layered glass nazar bead',None,'nazar',.277,.252,0,'1719ae')],
93:[('question hook and separate dot',None,'ink',.063,.058,0,'000000')],
94:[('fractured triangular metal',None,'fragment',.19,.141,0,'808080')],
95:[('rear-flare sculpture','0,1','flame',.101,.102,-.028,'ed6944'),('silvery triangular body and button','2,3,4,5','mecha',.155,.151,.017,'929292')],
96:[('softly beveled hexagonal wax',None,'wax',.15,.136,0,'eac338')],
}
# describe each profile separately; treatment describes inferred volumes only.
brief={
73:'Three overlapping solids, wood shaft, steel socket and flared scoop. Scoop face dished with a broad forward lip; rounded convex reverse.',
74:'Circular struck planchet, raised outer ring and G motif; concentric blank field on reverse with radial reed relief at the edge.',
75:'Ceramic chip with inset dash ring, six colored edge spots continuing around side; shallow counter-ring on reverse.',
76:'Thin bowed cardstock, rounded corners, intact front ace and inverse corner indices; restrained unprinted backing.',
77:'Full lunar sphere, visible crater rings and floors physically displaced, independent crater bowls modeled on reverse.',
78:'Rounded deep-purple fruit, subtle tapered upper pole, small dimple on back.',
79:'Pinned 2n game mesh. Real white translucent beveled shard, +Z is already its reviewed canonical front; original UVs unchanged. Normalized by reversible node transform only.',
80:'Domed translucent skull; both orbital sockets and nose opening go through the mesh, teeth taper forward, reverse recedes; black source alpha 0.20 replaces opaque gray.',
81:'Almost spherical orb with continuous equator and softer reverse shading; official teal rim and cyan center are preserved.',
82:'Four separately selectable elliptical berries in official overlap order. Slight axial offsets, each with an independent dimpled back; no added leaves.',
83:'Lobed turquoise cotton with rounded coalescent tufts under the official scalloped contour and soft form variation on both faces.',
84:'Solid triangular cyan sting with a tapering trilateral crown and softened corners, not a hollow triangular ring.',
85:'Golden Leaf reference: tapered continuous blade and stem, asymmetric camber and raised midrib. Reverse curves the opposite way with a subtler venous rib.',
86:'Eight-ribbed cactus; lobed radial thickness, raised central disk, underside inclines toward shallow central attachment.',
87:'Faceted, pointed cyan casing; projected black/white elliptical eye forms a continuous bulging lens. Back is simple ridged teal jewel.',
88:'Rounded triangular cyan dart with sloping keel and progressively narrowing tip; no invented lines on the icon.',
89:'Rounded cyan twig with three joined ends. Branches follow the silhouette’s medial widths and bend slightly in depth.',
90:'Rounded purple coral fork. Each branch swells and arcs differently front to back; no flat cut ends.',
91:'Closed spherical membrane with source straight alpha varying by rim, field and glint. Reverse translucent cyan with no duplicate painted glint.',
92:'Convex blue glass eye-bead, nested white, sky and charcoal enamel areas subtly stepped; plain cobalt back.',
93:'Two separated smoky closed volumes; the question hook and dot each has a softly inflated cross-section. Black front alpha 0.20.',
94:'Asymmetric triangular metal fragment, beveled vertices and angled fracture facets on the reverse.',
95:'Two editable parts, sculptural orange/yellow flare and solid gray wedge with a red light. No functional components.',
96:'Rounded golden hexagonal wax puck, chamfered shoulders and low uneven mold crown; slightly dipped reverse.'
}
sp['94_9']=[('tapered brown handle',[0,1],'shaft',.094,.096,-.018,'7d5b1f'),('forged head with raised rune',[2,3,4,5,6],'hammer',.15,.139,.024,'888888')]
brief['94_9']='Unique variant Mjölnir, matching official 94_9: separate tapered wood handle and rounded metal block, circular socket and bright cyan star rune raised from the front. The ordinary Fragment is distinct.'
def describe(n):return dict(id=94 if n=='94_9' else n,slug='mjolnir-unique' if n=='94_9' else names[n-73],source='https://florr.io/petals/%s.svg'%n,source_sha256=hashlib.sha256(Path(f'sources/{n}.svg').read_bytes()).hexdigest(),creator_spec=brief[n],front='+Z',up='+Y',build='unlit source pigments on lit editable physically shaded geometry',official_scope='2D front only; all depths, unobserved sides, backs and PBR are interpretations')
def specpng(r,ids):
 rr=copy.deepcopy(r)
 if isinstance(ids,str):
  g=rr[1]
  for ix,el in enumerate(list(g)):
   if ix not in map(int,ids.split(',')):g.remove(el)
 elif ids is not None:
  for ix,el in enumerate(list(rr)):
   if ix not in ids:rr.remove(el)
 return np.asarray(raster(E.tostring(rr),N))
def srgb(h): return tuple(ImageColor.getrgb('#'+h))
class Pack:
 def __init__(self,n):
  self.j={'asset':{'version':'2.0','generator':'Florr catalog · hand-profiled shell builder'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'buffers':[{}],'bufferViews':[],'accessors':[],'images':[],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],'textures':[],'materials':[],'meshes':[],'extras':describe(n)};self.bin=b''
 def buf(self,b,target=None):
  self.bin+=b'\0'*((-len(self.bin))%4);v={'buffer':0,'byteOffset':len(self.bin),'byteLength':len(b)};self.bin+=b
  if target:v['target']=target
  self.j['bufferViews'].append(v);return len(self.j['bufferViews'])-1
 def acc(self,a,t,dt):
  idx=t=='SCALAR';a=np.array(a,dtype=dt); v=dict(bufferView=self.buf(a.tobytes(),34963 if idx else 34962),componentType=5123 if dt=='<u2' else 5126,count=len(a),type=t);v['min']=a.min(0).reshape(-1).tolist();v['max']=a.max(0).reshape(-1).tolist();self.j['accessors'].append(v);return len(self.j['accessors'])-1
 def tex(self,a):
  out=io.BytesIO();Image.fromarray(a.astype('uint8')).save(out,'PNG');self.j['images'].append({'bufferView':self.buf(out.getvalue()),'mimeType':'image/png'});i=len(self.j['images'])-1;self.j['textures'].append({'source':i,'sampler':0});return i
 def mat(self,name,tex,metal,rough,trans):
  m=dict(name=name,pbrMetallicRoughness=dict(baseColorTexture={'index':tex},metallicFactor=metal,roughnessFactor=rough));m['doubleSided']=False
  if trans:m['alphaMode']='BLEND'
  self.j['materials'].append(m);return len(self.j['materials'])-1
 def mesh(self,name,p,no,uv,ix,mat):
  a={'POSITION':self.acc(p,'VEC3','<f4'),'NORMAL':self.acc(no,'VEC3','<f4'),'TEXCOORD_0':self.acc(uv,'VEC2','<f4')};assert len(p)<65536
  self.j['meshes'].append(dict(name=name,primitives=[dict(attributes=a,indices=self.acc(ix.reshape(-1),'SCALAR','<u2'),material=mat)]));k=len(self.j['nodes']);self.j['nodes'].append(dict(mesh=len(self.j['meshes'])-1,name=name));self.j['scenes'][0]['nodes'].append(k)
 def save(self,name):
  self.j['buffers'][0]={'byteLength':len(self.bin)};write(self.j,self.bin,name)
def write(j,b,name):
 s=json.dumps(j,separators=(',',':')).encode();s+=b' '*(-len(s)%4);b+=b'\0'*(-len(b)%4);out=struct.pack('<4sIIII',b'glTF',2,28+len(s)+len(b),len(s),0x4e4f534a)+s+struct.pack('<II',len(b),0x004e4942)+b;Path(name).write_bytes(out)
def sdist(mask):return nd.distance_transform_edt(mask)-nd.distance_transform_edt(~mask)
def norm(x):return x/np.maximum(1e-12,np.linalg.norm(x,axis=-1,keepdims=True))
def region(val,arr,c,w=1.5):
 mask=(np.max(abs(arr[:,:,:3].astype('int16')-np.array(srgb(c))),axis=2)<5)&(arr[...,3]>120)
 return nd.map_coordinates(nd.gaussian_filter(mask.astype('f4'),w),val,order=1)
def polys(mask):
 rings=contourpy.contour_generator(z=nd.gaussian_filter(mask.astype('f4'),1.0)).lines(.5)
 polys=[Polygon(r).simplify(.46,preserve_topology=True) for r in rings if len(r)>3 and Polygon(r).area>5];out=[]
 for p in sorted(polys,key=lambda p:-p.area):
  nested=[q for q in polys if q.area>p.area and q.contains(p.representative_point())]
  if len(nested)%2:continue
  holes=[q for q in polys if q.area<p.area and p.contains(q.representative_point()) and len([z for z in polys if p.area>z.area>q.area and z.contains(q.representative_point())])==0]
  out.append(Polygon(p.exterior.coords,[h.exterior.coords for h in holes]))
 return out
def tri(p,S):
 vv=[];ee=[];hh=[]
 for i,r in enumerate([p.exterior,*p.interiors]):
  ring=list(r.coords)[:-1];k=len(vv);vv.extend(ring);ee.extend([(k+j,k+(j+1)%len(ring))for j in range(len(ring))])
  if i:hh.append(list(Polygon(ring).representative_point().coords)[0])
 # Curvature-support contours along the front/back lips and around pierced holes.
 for inset in [.0075,.021,.043,.071]:
  off=p.buffer(-S*inset,quad_segs=3).simplify(.24)
  for comp in (off.geoms if off.geom_type=='MultiPolygon' else [off]):
   if comp.is_empty or comp.area<10 or comp.geom_type!='Polygon':continue
   for rr in [comp.exterior,*comp.interiors]:
    ring=list(rr.coords)[:-1]
    if len(ring)<3:continue
    k=len(vv);vv.extend(ring);ee.extend([(k+j,k+(j+1)%len(ring))for j in range(len(ring))])
 inp={'vertices':vv,'segments':ee}
 if hh:inp['holes']=hh
 t=triangle.triangulate(inp,'pq24a%.3fQ'%(S*S*.00019));v=t['vertices'];f=t['triangles'].astype('int32');bound=t['segments'].astype('int32');return v,f,bound
def shape(kind,x,y,dist,ax,by,peak,bpeak,vals,arr,sd,globalxy):
 # x,y are part-normalized to +/-1 on local axes; dist in global model units
 pos,neg=peak,bpeak; rel=np.clip(dist/max(.003,sd),0,1); bell=np.sqrt(np.maximum(0,2*rel-rel**2)); sph=np.sqrt(np.maximum(0,1-np.minimum(1,x*x+y*y)))
 # Most profiles have a small round transition at the silhouette rather than a straight side-wall.
 rad=np.sqrt(x*x+y*y); ang=np.arctan2(y,x);edge=1-np.exp(-dist/.014);s=edge
 def R(c,w=1.5):return region(vals,arr,c,w)
 if kind in ('moon','fruit','orb','berry','bubble','nazar'):s=np.sqrt(np.maximum(0,1-np.minimum(1,rad)**2));s=.73*s+.27*bell;front=pos*s;back=-neg*s
 else:front=pos*bell;back=-neg*bell
 if kind in ('coin','chip','wax','card'):
  bevel={'coin':.028,'chip':.034,'wax':.068,'card':.013}[kind]; shoulder=np.clip(dist/bevel,0,1);shoulder=np.sqrt(np.maximum(0,2*shoulder-shoulder**2));front=pos*shoulder;back=-neg*shoulder
  if kind=='coin':
   front+=.014*R('ffe783')+.016*R('f5bf39');back+=.015*np.exp(-((rad-.76)/.055)**2)*s;front+=.003*np.cos(ang*70)*np.exp(-(dist/.032)**2)*s;back-=.003*np.cos(ang*70)*np.exp(-(dist/.032)**2)*s
  if kind=='chip':
   front-=.003*R('4772d0');back+=.011*np.exp(-((rad-.68)/.06)**2)*s
  if kind=='card':
   warp=.041*x*y+.012*(x*x-y*y);front+=warp;back+=warp
  if kind=='wax':
   front+=.012*(1-rad**2)*s;back+=.016*np.exp(-rad**2/.3)*s
 if kind=='moon':
  front+=s*(.012*R('7c7c7c',3)-.036*R('999999',3))
  for cx,cy,sz in [(-.29,.25,.23),(.45,.36,.143),(.35,-.37,.24),(-.43,-.47,.121),(-.72,.03,.08)]:
   d=np.hypot(x-cx,y-cy)/sz;back+=s*(.034*np.exp(-(d/.72)**2)-.010*np.exp(-((d-1)/.25)**2))
 if kind in ('fruit','berry'):
  back+=s*.019*np.exp(-((x+.19)**2+(y-.32)**2)/.055)
 if kind=='nazar':
  front+=s*(.009*R('ffffff')+.019*R('88c9f9')+.028*R('292f33'))
 if kind=='shaft':front=pos*bell;back=-neg*bell
 if kind=='hammer':
  shoulder=np.clip(dist/.048,0,1);shoulder=np.sqrt(np.maximum(0,2*shoulder-shoulder**2));front=pos*shoulder+.016*(R('29f2e5')+R('21c4b9'));back=-neg*shoulder*(.98+.028*y)
 if kind=='scoop':
  front=pos*bell*(.78-.70*np.exp(-(x*x+y*y)/.60))+.008*s;back=-neg*bell*(1-.12*x)
 if kind=='skull':
  grow=.55+.45*np.clip((y+.85)*.90,0,1);front=pos*grow*(.63*bell+.37*s);back=-neg*grow*bell
 if kind=='cotton':
  puff=.78+.15*np.cos(4*ang+.65)*np.minimum(1,rad*1.7)+.055*np.cos(7*ang-.6)*rad;front=pos*bell*puff;back=-neg*bell*(.89+.1*np.sin(5*ang)*rad)
 if kind in ('spike','dart','fragment','mecha'):
  # medial crest collapses naturally into thin tips, signed wedge under broad reverse
  front=pos*(.74*np.clip(rel*1.35,0,1)+.26*bell)*(.86+.15*y);back=-neg*(.58*bell+.42*np.clip(rel*1.6,0,1))*(.96+.10*x-.09*y)
  if kind=='mecha':front+=.018*(R('ff0000')+R('cf0000'))
 if kind=='leaf':
  along=(x*.47+y*.91); width=(x*.91-y*.47)
  curl=.048*along**2-.016*along+.029*width;ridge=R('35b8c6',3)*np.clip(dist/.064,0,1)
  front=pos*bell*(.80+.13*along)+.029*ridge+curl;back=-neg*bell-.026*ridge+curl
 if kind=='cactus':
  ribs=.85+.105*np.cos(8*ang)*rad;front=pos*bell*ribs+.015*R('6be5f2',3);back=-neg*bell*(.82+.15*np.cos(8*ang)*rad)+.034*s*np.exp(-rad**2/.09)
 if kind=='eye':
  facet=np.clip(rel*1.29,0,1);front=pos*(.78*facet+.22*bell)+.031*R('111111',3)+.05*R('eeeeee',4);back=-neg*(.62*facet+.38*bell)
 if kind in ('coral','twig'):
  bend=(.047*(x*x-.31)+.041*y*x) if kind=='coral' else .054*y*x-.029*x
  front+=bend;back+=bend
 if kind=='ink':front=pos*bell;back=-neg*bell
 if kind=='flame':front=pos*bell*(1+.3*y);back=-neg*bell
 return front,back
def material(kind):
 if kind in ('coin','fragment','mecha','scoop'):return .34,.38
 if kind in ('orb','berry','fruit','bubble','nazar','eye'):return .04,.31
 if kind in ('cotton','card','moon'):return 0,.82
 return .04,.53
def process(n):
 out='variants/094-unique-mjolnir.glb' if n=='94_9' else f'models/{n:03d}-{names[n-73]}.glb'
 if n==79:
  b=Path('private/glass.glb').read_bytes();sl=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+sl]);bi=b[28+sl:];a=j['accessors'][j['meshes'][0]['primitives'][0]['attributes']['POSITION']];lo,hi=np.array(a['min']),np.array(a['max']);fac=1/max(hi-lo);off=-(lo+hi)/2*fac;j['nodes'][0].update(scale=[fac]*3,translation=off.tolist());ex=describe(n);ex['normalization']={'uniformScale':fac,'translation':off.tolist(),'rotation':'identity'};ex['mesh_credit']='Llhleo/2n-spatial-world @ cef6b23dd5759e04311300d4bcad94cdc35ed5b7 / public/assets/garden-petals/glass.glb';ex['source_glb_sha256']=hashlib.sha256(b).hexdigest();j['extras']=ex;write(j,bi,out);return
 r=E.parse(f'sources/{n}.svg').getroot()
 assert list(r)[-1].get('fill')=='#fff' and list(r)[-2].get('stroke')=='#000'
 for el in list(r)[-2:]:r.remove(el)
 whole=specpng(r,None);alpha=whole[:,:,3];opaque=alpha>alpha.max()*.46;ys,xs=np.where(opaque);S=max(np.ptp(ys)+1,np.ptp(xs)+1);cx=(max(xs)+min(xs))/2;cy=(max(ys)+min(ys))/2; pack=Pack(n); trans=n in (80,91,93)
 # Projected per-pixel front colors: chrome/alpha come from actual original RGBA, not recolored cached previews.
 for name,ids,kind,up,down,shift,hue in sp[n]:
  img=specpng(r,ids) if ids is not None else whole;A=img[:,:,3];mask=A>max(1,A.max()*.47);rows,cols=np.where(mask);y0,y1=max(0,rows.min()-6),min(N,rows.max()+7);x0,x1=max(0,cols.min()-6),min(N,cols.max()+7);arr=whole[y0:y1,x0:x1];part=img[y0:y1,x0:x1];mask=mask[y0:y1,x0:x1];d=sdist(mask); P=polys(mask)
  # Independent front / reverse charts packed vertically; pad edge RGB+alpha from nearest interior.
  valid=arr[:,:,3]>(5 if trans else 205);_,idx=nd.distance_transform_edt(~valid,return_indices=True);F=arr[idx[0],idx[1]].copy()
  if not trans:F[:,:,3]=255
  # Preserve plateau alpha around the geometric boundary instead of double-applying raster coverage.
  # Sampling anti-aliased fringe alpha into a reverse UV chart creates radial stripes on clear forms.
  if kind in ('ink','skull'):F[:,:,:3]=0;F[:,:,3]=51
  if kind=='bubble':F[d<2]=np.asarray([66,227,245,178],dtype='u1')
  H,W=F.shape[:2];yy,xx=np.indices((H,W));xx=(xx-(W-1)*.5)/((W-12)*.5);yy=-((yy-(H-1)*.5)/((H-12)*.5));rad=np.hypot(xx,yy);ang=np.arctan2(yy,xx);B=np.ones_like(F);accent=1+.028*(.55*xx+.7*yy)-.024*rad
  if kind=='coin':accent+=.065*np.exp(-((rad-.80)/.026)**2)-.044*np.exp(-((rad-.75)/.028)**2)
  if kind=='chip':
   dot=Rim=(rad>.86)&(np.cos(ang*6-.15)>.62);B[:,:,:3]=np.where(dot[:,:,None],np.array(srgb('4772d0')),np.array(srgb(hue)));accent-=.06*np.exp(-((rad-.69)/.024)**2)
  else:B[:,:,:3]=srgb(hue)
  if kind in ['twig','coral','shaft']:accent+=.015*np.sin(yy*3.2+xx*1.3)
  if kind=='leaf':accent-=.035*np.exp(-((xx*.91-yy*.47)/.09)**2)
  B[:,:,:3]=np.clip(B[:,:,:3]*accent[:,:,None],0,255);B[:,:,3]=89 if kind=='bubble' else (51 if trans else 255)
  # Extend perimeter pigment onto the reverse shoulder to eliminate a hard UV chart change at grazing angles.
  _,boundaryidx=nd.distance_transform_edt(mask,return_indices=True)
  edgeRGBA=F[boundaryidx[0],boundaryidx[1]].astype('f4')
  if kind in ('skull','ink'):edgeRGBA[:]=[0,0,0,51]
  if kind=='bubble':edgeRGBA[:]=[66,227,245,178]
  w=np.clip((np.maximum(d,0)/max(S*.12,8)),0,1);w=w*w*(3-2*w)
  B=np.uint8(np.clip(B*w[:,:,None]+edgeRGBA*(1-w[:,:,None]),0,255))
  atlas=np.asarray(Image.fromarray(np.vstack((F,B))).resize((512,1024),Image.Resampling.LANCZOS));tex=pack.tex(atlas);metal,rough=material(kind);mat=pack.mat(name,tex,metal,rough,trans)
  for pi,p in enumerate(P):
   v,f,edges=tri(p,S);rawx,rawy=v.T;vals=np.stack((rawy,rawx));dist=np.maximum(0,nd.map_coordinates(d.astype('f4'),vals,order=1))/S
   front,back=shape(kind,(rawx-W*.5)/((W-12)*.5),-(rawy-H*.5)/((H-12)*.5),dist,W/S,H/S,up,down,vals,arr,max(1,d.max())/S,None)
   # Exactly coplanar equator for rotating spheres and softly-eased non-spherical shoulders.
   onboundary=np.where(shapely.distance(shapely.points(v[:,0],v[:,1]),p.boundary)<.0001)[0]
   if kind in ('moon','fruit','orb','berry','bubble','nazar'):front[onboundary]=0;back[onboundary]=0
   core={'card':.004,'coin':.038,'chip':.034,'wax':.041,'hammer':.045}.get(kind,.003)
   pxy=np.c_[((rawx+x0)-cx)/S,(cy-(rawy+y0))/S];nv=len(v);verts=np.vstack([np.c_[pxy,front+shift+core],np.c_[pxy,back+shift-core]])
   # triangle returns CCW screen coordinates, Y inversion gives CW in glTF.
   if np.median(np.cross(verts[f[:,1]]-verts[f[:,0]],verts[f[:,2]]-verts[f[:,0]])[:,2])<0:f=f[:,::-1]
   # Derive *directed* boundary from front orientation.
   e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);uk,inv,ct=np.unique(np.sort(e,1),axis=0,return_inverse=True,return_counts=True);e=e[ct[inv]==1];a,b=e.T
   faces=np.vstack((f,f[:,::-1]+nv,np.c_[b,a,a+nv],np.c_[b,a+nv,b+nv])); UV=np.c_[(rawx+.5)/W,(rawy+.5)/H];ua=UV.copy();ua[:,1]*=.5;ub=ua.copy();ub[:,1]+=.5;UV=np.vstack((ua,ub))
   fn=np.cross(verts[faces[:,1]]-verts[faces[:,0]],verts[faces[:,2]]-verts[faces[:,0]]);normal=np.zeros_like(verts)
   for k in range(3):np.add.at(normal,faces[:,k],fn)
   normal=norm(normal)
   # Isolate rim UVs from the discontinuity between front and back charts.
   # Map each side wall along its nearest official perimeter color (not across the atlas).
   bd=np.unique(e);rimidx=np.zeros(nv,dtype='int32');rimidx[bd]=np.arange(len(bd));rfaces=faces[2*len(f):];new=np.where(rfaces<nv,2*nv+rimidx[rfaces%nv],2*nv+len(bd)+rimidx[rfaces%nv]);faces=np.vstack([faces[:2*len(f)],new])
   verts=np.vstack([verts,verts[bd],verts[bd+nv]]);normal=np.vstack([normal,normal[bd],normal[bd+nv]]);UV=np.vstack([UV,ua[bd],ua[bd]])
   pack.mesh(name+(' '+str(pi+1) if len(P)>1 else ''),verts,normal,UV,faces,mat)
 pack.save(out)
if __name__=='__main__':
 for n in map(int,sys.argv[1:]):
  process(n);print('BUILT',n,flush=True)
