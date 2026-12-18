"""2n catalog, sculpt studies 025–048. All geometry primitives indexed TRIANGLES in glTF2; +Z face, +Y up unless inherited. Official vector used as proportional caliper and face palette. No splats. Run reference.py then this file."""
import io,json,math,re,struct,hashlib,urllib.request
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
from scipy import ndimage as nd
from PIL import Image
from reference import ROOT,CACHE
MODEL=ROOT/'models';MODEL.mkdir(exist_ok=True)
NAMES='corn sand pincer yucca magnet yggdrasil starfish pearl lightning jelly claw shell cutter dahlia uranium sponge soil fang third-eye peas stick clover powder air'.split()
LEG={26:'desert-petals/sand',27:'desert-petals/pincer',31:'ocean-petals/starfish',32:'ocean-petals/pearl',36:'ocean-petals/shell',44:'jungle-petals/peas',45:'desert-petals/stick',46:'garden-petals/clover'}
PIN='cef6b23dd5759e04311300d4bcad94cdc35ed5b7'
D={
25:'Dented kernel with an asymmetric starchy crown, rounded flanks, and recessed germ with crease at the base.',
28:'Fleshy spear leaf. Longitudinal S-curl, transverse fold, rounded midrib and underside lateral channels, based on the project Golden Leaf fold.',
29:'Bent U-bar with rounded magnetic poles, chamfered cross section and two shallow pole-face rings on the reverse; lacquer follows each pole.',
30:'Dry Yggdrasil leaf. Rolled tips and serrations, alternating folded lamina, raised veins against recessed intervein tissue, thicker woody stem. Golden Leaf reference.',
33:'Stellated cyan discharge crystal: alternating sharp ridges and separated tapering radial points converge on a high irregular core.',
34:'Viscous translucent bead, domed skin with uneven lower envelope and bubble pockets aligned to the icon. Partial alpha on the face is intentional.',
35:'Dark bifid hook, swept arched shell with a hollowed attachment socket and growth ridges on its reverse; tapered split end.',
37:'Eight-point steel cutter ring. Open central bore with concentric bevel, alternating pitched teeth, and honed edges.',
38:'Three independent rose-pink florets with individual domes, variable depth and scalloped green sepal collars tucked into the reverse.',
39:'Green ore crystal with a heptagonal crown and cleavage facets on the underside; broken mineral terraces step inward.',
40:'Lobed sea sponge with a convex crown, reverse side carved with irregular pore cups and nested shallow lips.',
41:'Ochre clod. Sloping fractured cap, granular underside with gravel islands, branching channels and chipped planes.',
42:'Tapered red tooth with a curved spine, sharpened edges, and a hollow growth bowl plus transverse striations at the root.',
43:'Vertical almond eye with raised pale lens, pinched lids and ribbed posterior optic bulb. No invented iris on the official face.',
47:'Volumetric cluster of chalk grains. Each official circular grain contributes its own offset 3D spherical lobe and crystalline back, not one white slab.',
48:'Air: official art has zero object paths. Three wispy, horizontally separated stream surfaces viewed exactly edge-on in the canonical view. The side-only convention is illustrative, not an official shape.'}
SIZE=352
def refi(i):
 im=Image.open(CACHE/f'h{i}.png').convert('RGBA');box=im.getbbox();l,t,r,b=box;k=max(r-l,b-t)/(.93*SIZE);cx=(r+l)/2;cy=(t+b)/2
 im=im.transform((SIZE,SIZE),Image.Transform.AFFINE,(k,0,cx-k*SIZE/2,0,k,cy-k*SIZE/2),resample=Image.Resampling.BICUBIC)
 return np.array(im), (cx/12,cy/12,k*SIZE/12)
def sculpt(i,a,coords):
 s=SIZE;iy,ix=np.indices(a.shape[:2]);x=(ix+.5)/s-.5;y=.5-(iy+.5)/s
 m=a[...,3]>int(a[...,3].max()*(.12 if i==34 else .49));d=(nd.distance_transform_edt(m)-nd.distance_transform_edt(~m))/s;q=np.maximum(d,0);n=np.clip(q/.032,0,1);rim=np.sqrt(n*(2-n))
 _,idx=nd.distance_transform_edt(~m,return_indices=True);A=a[idx[0],idx[1]].copy();C=A[...,:3].astype(float);alpha=A[...,3].astype(float)
 def ga(x,y,u,v,wx,wy):return np.exp(-((x-u)/wx)**2-((y-v)/wy)**2)
 def grain(x,y):return np.sin(152*x+16*y)*np.sin(90*y-8*x)
 def cut(v,w):return np.exp(-(v/w)**2)
 def lin(u,k):return np.clip(u*k,0,1)
 R=np.hypot(x,y);T=np.arctan2(y,x);back=C.copy(); l=1+0*x;f=np.zeros_like(x);b=f.copy();mid=f.copy();detail=f.copy();rough=.66;metal=0.
 def ink(rgb,weight):
  nonlocal back
  z=np.clip(weight,0,1)[...,None];back=back*(1-z)+np.array(rgb)*z
 if i==25:
  u=.77*x-.64*y;v=.64*x+.77*y;mid=.12*u-.17*v*v
  shell=(1-np.exp(-q/.14))**.67;germ=ga(u,v,.11,-.09,.105,.19);crease=cut(u-.16-.40*v*v,.017)*ga(u,v,.12,-.12,.32,.23)
  f=.028+.22*shell*(1-.17*np.sin(5*v));b=.045+.16*shell-.084*germ-.029*crease;ink([198,145,24],.6*germ+.44*crease);l=1+.014*grain(x,y)
 elif i in [28,30]:
  if i==28:u=.54*x+.84*y;v=-.84*x+.54*y
  else:u=.74*x-.68*y;v=.68*x+.74*y
  rib=cut(v-.026*np.sin(u*7),.025);second=cut(np.sin(30*(u-.55*abs(v))),.29)*np.exp(-abs(v)*3)
  if i==28:
   mid=.068*np.sin(5.2*u)+.24*u*v+.18*v*v;f=.034+.072*(1-np.exp(-q/.082))+.025*rib;b=.027+.048*(1-np.exp(-q/.10))+.032* rib+.011*second;ink([73,123,45],.31*second);ink([140,179,68],.45*rib)
  else:
   raised=np.clip((C[...,0]-136)/32,0,1);mid=.082*np.sin(7*u-.32)+.56*v*v+.027*np.sin(24*u+6*v)*np.clip(abs(v)*4,0,1);f=.016+.037*(1-np.exp(-q/.04))+.031*raised;b=.021+.024*(1-np.exp(-q/.046))+.021*raised+.008*second;ink([107,83,42],.22*(1-raised));ink([185,153,83],.17*raised)
 elif i==29:
  rough=.36;metal=.29
  crown=np.sqrt(np.clip(1-(1-q/.158)**2,0,1));mid=.014*y;f=.029+.106*crown;b=.041+.093*crown
  end1=ga(x,y,-.08,.32,.09,.085);end2=ga(x,y,.31,.15,.09,.08);ends=end1+end2;ring=cut(ends-.56,.13);b+=.012*ring-.010*ends;ink([150,159,172],.42*ends+.18*ring)
 elif i==33:
  main=1-np.clip(R/.47,0,1);facet=(.5+.5*np.cos(10*T-1.57)); f=.008+main*(.065+.18*facet);b=.011+main*(.085+.08*(1-facet));mid=.04*x-.03*y+(.035*np.sin(4*T+.4)*R);ink([45,185,208],.75*(1-facet));ink([143,255,246],.65*facet*main);rough=.31;metal=.1
 elif i==34:
  sph=np.sqrt(np.clip(1-(R/.469)**2,0,1));bubbles=np.clip((alpha-92)/64,0,1)*np.clip(q/.095,0,1)
  bubbles=nd.gaussian_filter(bubbles,2.4);f=.006+.28*sph+.012*bubbles;b=.006+.24*sph*(1+.07*np.sin(5*T)*R)-.026*bubbles;ink([216,156,245],.33+.40*bubbles);rough=.22
 elif i==35:
  socket=ga(x,y,-.30,.15,.112,.086);rings=cut(np.sin(33*(x+.6*y*y+.22*y)),.37)
  mid=.077*np.sin(x*6)-.13*y;sw=(1-np.exp(-q/.078))*(1.10-.63*(x+.4))
  f=.022+.137*sw;b=.026+.14*sw-.094*socket+.014*rings*sw;ink([128,75,57],.52*socket+.16*rings*sw);rough=.52
 elif i==37:
  rough=.34;metal=.6;angle=(T+np.pi)*8;ridge=np.sin(angle);tooth=np.clip((R-.32)/.13,0,1)
  mid=.019*np.sin(angle)*tooth;f=.008+.044*(1-np.exp(-q/.018))+.026*(.5+.5*ridge)*tooth;b=.008+.044*(1-np.exp(-q/.019))+.011*cut(R-.351,.008)
  ink([71,77,82],.7*cut(R-.347,.014)+.32*tooth);ink([46,48,53],.5*(1-tooth))
 elif i==38:
  lab,cnt=nd.label(m);cent=nd.center_of_mass(m,lab,list(range(1,cnt+1)));assert cnt==3
  for j,(cy,cx) in enumerate(cent):
   h=(iy-cy)/s;v=(ix-cx)/s;local=lab==j+1;rad=q[local].max()+1/s;r=np.hypot(h,v);sp=np.sqrt(np.clip(1-(r/rad)**2,0,1));sepal=np.clip(1-r/(rad*(.44+.13*np.cos(5*np.arctan2(h,v)+j))),0,1)
   f+=local*(.017+(.125+.012*j)*sp);b+=local*(.022+.083*sp+.024*sepal);mid+=local*.035*(j-1);ink([117,135,76],local*lin(sepal,6)*.75);ink([96,106,55],local*sepal*.7)
 elif i==39:
  crystal=1-np.clip((abs(x*.84+y*.54)*.85+abs(x*.25-y*.98)*.67)/.51,0,1);crest=np.maximum.reduce([.54*x+.22*y,-.35*x+.44*y,-.10*x-.47*y]);terr=np.clip(1-abs(q-.093)/.035,0,1);fac=np.floor((T+np.pi)*7/(2*np.pi))
  f=.025+.17*crystal+.05*(q>.082)*lin(q-.082,25);b=.045+.30*np.maximum(.01,.44-crest)+.039*terr;mid=.052*x+.038*y;ink([112,168,52],.15+.10*(fac%4));ink([132,208,68],.46*terr);rough=.47
 elif i==40:
  g=0*x;lips=0*x
  for j in range(31):
   ang=j*2.4001;r=.395*np.sqrt((j+.34)/31.);cx=r*np.cos(ang)+.025*np.sin(j*2);cy=r*np.sin(ang);rr=np.hypot((x-cx)*(.91+.13*np.cos(j)),y-cy);w=.017+.024*(.5+.5*np.sin(j*5.46));g=np.maximum(g,np.exp(-(rr/w)**2));lips=np.maximum(lips,cut(rr-w*1.29,w*.33))
  sw=1-np.exp(-q/.14);mid=.04*np.sin(8*x+3*y)+.038*y;f=.027+.145*sw+.012*np.cos(7*T)*R;b=.040+.161*sw-.068*g+.014*lips;ink([154,103,63],.56*g);ink([253,219,164],.38*lips);l=1+.018*grain(x,y)
 elif i==41:
  # Voronoi chips with fractured boundaries and coherent broad planes.
  rng=np.random.default_rng(4101);seeds=rng.uniform(-.6,.6,(29,2));near=np.full(x.shape,999.);nxt=near.copy();ixx=np.zeros(x.shape,int)
  for j,(cx,cy) in enumerate(seeds):
   ds=(x-cx)**2+(y-cy)**2;new=ds<near;nxt=np.where(new,near,np.minimum(nxt,ds));ixx=np.where(new,j,ixx);near=np.minimum(near,ds)
  crack=np.exp(-np.sqrt(np.maximum(0,nxt-near))/.035);chip=(.5+.5*np.sin(ixx*17.1));sw=1-np.exp(-q/.11);mid=.06*x-.049*y;f=.035+sw*(.159-.049*np.maximum(abs(x-.03),abs(y+.11)));b=.033+sw*(.128+.058*chip-.042*crack);ink([63,48,28],.55*crack+.24*chip);l=1+.03*grain(x,y)
 elif i==42:
  u=-.58*x+.82*y;v=.82*x+.58*y;ridge=cut(v+.48*u*u-.04,.055);root=ga(u,v,.29,.02,.085,.085);groove=cut(np.sin(35*u+.6*np.sin(15*v)),.37)
  mid=.135*np.sin(3*u)+.21*v*u;sw=(1-np.exp(-q/.068))*(.8+.62*u);f=.017+.129*sw+.041*ridge*sw;b=.029+.14*sw-.088*root+.012*groove*sw;ink([208,70,54],.43*root);ink([100,21,29],.17*groove);rough=.39
 elif i==43:
  lens=np.clip((C[...,0]-17)/219,0,1);oval=np.sqrt(np.clip(1-(x/.229)**2-(y/.46)**2,0,1));optic=ga(x,y,.015,-.065,.103,.12);fiber=.5+.5*np.sin(18*T+3*R)
  mid=.032*y;f=.028+.14*oval+.063*lens*oval;b=.021+.147*oval+.060*optic+.014*fiber*oval;ink([61,58,71],.74*oval);ink([122,106,123],.47*optic+.11*fiber*oval);rough=.29
 elif i==47:
  cx,cy,scale=coords;faces=ET.parse(CACHE/'47.svg').getroot();f[:]=-.6;b[:]=-.6;winner=0*x
  for j,face in enumerate(list(faces)[:-2]):
   px,py=map(float,re.match(r'M([-\d.]+) ([-\d.]+)',face.get('d')).groups());radius=5.714/scale;dx=x-(px-5.714-cx)/scale;dy=y+(py-cy)/scale;ball=np.sqrt(np.maximum(0,radius*radius-dx*dx-dy*dy));v=np.sin(j*2.6)*.062;r2=dx*dx+dy*dy;ff=np.where(r2<radius**2,v+ball*(.84+.12*np.cos(j)),-.7);bb=np.where(r2<radius**2,-v+ball*(.80+.115*np.sin(j+1)),-.7);winner=np.where(bb>b,j,winner);f=np.maximum(f,ff);b=np.maximum(b,bb)
  f=np.maximum(.012,f);b=np.maximum(.012,b);rim=np.sqrt(np.clip(q/.008,0,1));ink([197,202,209],.10+.20*(.5+.5*np.sin(winner*2.13)));l=1+.018*grain(x,y);rough=.86
 # Rim curvature closes front and reverse onto the exact traced contour. Front and reverse receive separate color coordinates.
 f=mid+rim*np.maximum(.004,f);b=mid-rim*np.maximum(.004,b);back=np.clip(back*l[...,None],0,255).astype('uint8')
 if i==34:
  # Boundary AA belongs to the projected silhouette, not its physical material. Edge texels must not create a dark equatorial zipper.
  A[q<.012]=[250,156,255,178];back[q<.012]=[235,157,253]
 tex=np.concatenate((A,np.dstack([back,A[...,3]])),axis=1)
 return d,mid,f,b,tex,rough,metal
def sample(a,p):return nd.map_coordinates(a,p[:,::-1].T,order=1,mode='nearest')
def tess(d,mid,f,b):
 # A triangular cut-cell mesh exactly follows oriented outer and hole boundaries; boundary welds after UV splitting.
 k=76;xx,yy=np.meshgrid(np.linspace(0,SIZE-1,k),np.linspace(0,SIZE-1,k));v=np.stack([xx.ravel(),yy.ravel()],1);t=np.arange(k*k).reshape(k,k);a0=t[:-1,:-1].ravel();ss=np.concatenate((np.stack([a0,a0+k+1,a0+1],1),np.stack([a0,a0+k,a0+k+1],1)))
 ds=sample(d,v);c=ds[ss]>0;nf=c.sum(axis=1);ff=ss[nf==3].tolist();vv=v.tolist();edges={};ob=[]
 for tri in ss[(nf>0)&(nf<3)]:
  pol=[]
  for k0,k1 in zip(tri,np.roll(tri,-1)):
   if ds[k0]>0:pol.append(k0)
   if (ds[k0]>0)!=(ds[k1]>0):
    pair=tuple(sorted([k0,k1]))
    if pair not in edges:
     u=ds[k0]/(ds[k0]-ds[k1]);u=np.clip(u,.0001,.9999);edges[pair]=len(vv);ob.append(len(vv));vv.append((v[k0]*(1-u)+v[k1]*u).tolist())
    pol.append(edges[pair])
  for j in range(1,len(pol)-1):ff.append([pol[0],pol[j],pol[j+1]])
 ff=np.array(ff);used,remap=np.unique(ff,return_inverse=True);ff=remap.reshape(-1,3);uv0=np.asarray(vv)[used];bound=np.isin(used,ob);n=len(used);xy=(uv0+.5)/SIZE-.5;xy[:,1]*=-1
 z1=sample(f,uv0);z2=sample(b,uv0);mm=sample(mid,uv0);z1[bound]=mm[bound];z2[bound]=mm[bound]
 v=np.r_[np.c_[xy,z1],np.c_[xy,z2]];ts=np.r_[ff,n+ff[:,::-1]];uv=(uv0+.5)/SIZE;uv=np.concatenate((uv*[.5,1],uv*[.5,1]+[.5,0]))
 ns=np.zeros_like(v);face=np.cross(v[ts[:,1]]-v[ts[:,0]],v[ts[:,2]]-v[ts[:,0]]); 
 for j in range(3):np.add.at(ns,ts[:,j],face)
 ns[:n][bound]+=ns[n:][bound];ns[n:][bound]=ns[:n][bound];ns/=np.maximum(1e-20,np.linalg.norm(ns,axis=1)[:,None]);return v,ns,uv,ts
def polar(d,mid,f,b,hole):
 # Recover each honed point and the exact bore along dense rays. Grid cut cells blunt very acute tips.
 na=560;nr=18;aa=np.arange(na)*2*np.pi/na;ds=np.linspace(.0,.68,1101)*SIZE;ux=np.cos(aa);uy=np.sin(aa);cx=cy=(SIZE-1)*.5
 ras=np.stack([(cy+uy[:,None]*ds),(cx+ux[:,None]*ds)]);inside=nd.map_coordinates(d,ras,order=1)>0
 lo=np.argmax(inside,axis=1);hi=inside.shape[1]-1-np.argmax(inside[:,::-1],axis=1);inner=(ds[lo]+ds[np.maximum(0,lo-1)])*.5;outer=(ds[hi]+ds[np.minimum(len(ds)-1,hi+1)])*.5;p=[];tris=[];bound=[]
 if not hole:p.append([cx,cy])
 for k in range(nr+1 if hole else nr):
  rr=inner+(outer-inner)*(k/nr) if hole else outer*((k+1)/nr)
  ofs=len(p);p.extend(np.stack([cx+ux*rr,cy+uy*rr],1))
  if (hole and k in [0,nr]) or (not hole and k==nr-1):bound.extend(range(ofs,ofs+na))
  for j in range(na):
   v=ofs+j;w=ofs+(j+1)%na
   if k==0:
    if not hole:tris.append([0,w,v])
   else:tris.extend([[v-na,w,v],[v-na,w-na,w]])
 p=np.array(p);tri=np.array(tris);n=len(p);z1=sample(f,p);z2=sample(b,p);mm=sample(mid,p);z1[bound]=mm[bound];z2[bound]=mm[bound];xy=(p+.5)/SIZE-.5;xy[:,1]*=-1;vv=np.r_[np.c_[xy,z1],np.c_[xy,z2]];tt=np.r_[tri,n+tri[:,::-1]];uu=(p+.5)/SIZE;uv=np.r_[uu*[.5,1],uu*[.5,1]+[.5,0]];nn=np.zeros_like(vv);fac=np.cross(vv[tt[:,1]]-vv[tt[:,0]],vv[tt[:,2]]-vv[tt[:,0]])
 for k in range(3):np.add.at(nn,tt[:,k],fac)
 ib=np.array(bound);nn[ib]+=nn[n+ib];nn[n+ib]=nn[ib];nn/=np.maximum(1e-20,np.linalg.norm(nn,axis=1)[:,None]);return vv,nn,uv,tt
def jelly(a,coords):
 # Two parametric halves share an identical equator, without a clamped rim or cut-cell normals.
 cx,cy,span=coords;ox=(55-cx)/span;oy=(cy-47.857)/span;rad=19.2855/span;na=160;nr=34;vs=[];ts=[];us=[];equators=[];sm=nd.gaussian_filter(np.clip((a[:,:,3].astype(float)-92)/62,0,1),2.4)
 for side in [1,-1]:
  off=len(vs);vs.append([ox,oy,.28 if side==1 else -.24]);us.append([(.5+ox)*.5+(.5 if side<0 else 0),.5-oy]);start=len(vs)
  for k in range(1,nr+1):
   ang=(np.pi/2)*k/nr;th=np.arange(na)*2*np.pi/na;sa=np.sin(ang);ca=np.cos(ang);x=ox+rad*sa*np.cos(th);y=oy+rad*sa*np.sin(th);uu=np.stack([x+.5,.5-y],1);bu=sample(sm,uu*SIZE-.5);z=(.28+.012*bu*ca**2)*ca if side==1 else -(.24-.020*bu*ca**2)*ca;vs.extend(np.stack([x,y,z],1));us.extend(uu*[.5,1]+([0,0] if side==1 else [.5,0]))
   begin=start+(k-1)*na
   if k==nr:equators.append(np.arange(begin,begin+na))
   for j in range(na):
    q=begin+j;w=begin+(j+1)%na
    faces=[[off,q,w]] if k==1 else [[q-na,q,w],[q-na,w,w-na]]
    ts.extend(faces if side==1 else [f[::-1] for f in faces])
 v=np.array(vs);t=np.array(ts);u=np.array(us);nn=np.zeros_like(v);face=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
 for j in range(3):np.add.at(nn,t[:,j],face)
 l,r=equators;nn[l]+=nn[r];nn[r]=nn[l];nn/=np.maximum(1e-20,np.linalg.norm(nn,axis=1)[:,None]);return v,nn,u,t
def multi(d,mid,f,b):
 ls,count=nd.label(d>0);vs=[];ns=[];us=[];ts=[];off=0
 for j in range(1,count+1):
  m=ls==j;dd=(nd.distance_transform_edt(m)-nd.distance_transform_edt(~m))/SIZE;v,n,u,t=tess(dd,mid,f,b);vs.append(v);ns.append(n);us.append(u);ts.append(t+off);off+=len(v)
 return np.vstack(vs),np.vstack(ns),np.vstack(us),np.vstack(ts)
def pack(i,v,n,u,t,img,r=.7,m=0):
 name=NAMES[i-25];data=bytearray();views=[];access=[]
 def buf(d):
  while len(data)%4:data.append(0)
  vid=len(views);views.append({'buffer':0,'byteOffset':len(data),'byteLength':len(d)});data.extend(d);return vid
 def acc(v,dt,ct,ty):
  z=np.array(v,dtype=dt);d={'bufferView':buf(z.tobytes()),'componentType':ct,'count':len(z),'type':ty}
  if ty=='VEC3':d.update(min=z.min(0).tolist(),max=z.max(0).tolist())
  access.append(d);return len(access)-1
 at={'POSITION':acc(v,'<f4',5126,'VEC3'),'NORMAL':acc(n,'<f4',5126,'VEC3'),'TEXCOORD_0':acc(u,'<f4',5126,'VEC2')};ind=acc(t.ravel(),'<u2',5123,'SCALAR');im=Image.fromarray(img);w=io.BytesIO();im.save(w,format='PNG',compress_level=6);tex=buf(w.getvalue());mat={'name':name+' • signature / modeled reverse','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':m,'roughnessFactor':r},'doubleSided':i==48}
 if i in [34,48]:mat['alphaMode']='BLEND'
 j={'asset':{'version':'2.0','generator':'2n Petal Studies | species-specific solid sculpture'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':name}],'meshes':[{'name':name,'primitives':[{'attributes':at,'indices':ind,'material':0}]}],'extras':{'officialSVG':f'https://florr.io/petals/{i}.svg','description':D[i],'signatureFront':'+Z','up':'+Y'},'materials':[mat],'textures':[{'sampler':0,'source':0}],'samplers':[{'wrapS':33071,'wrapT':33071,'minFilter':9987,'magFilter':9729}],'images':[{'bufferView':tex,'mimeType':'image/png'}],'accessors':access,'bufferViews':views,'buffers':[{'byteLength':len(data)}]}
 js=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode();js+=b' '*(-len(js)%4);data+=b'\0'*(-len(data)%4);raw=struct.pack('<III',0x46546c67,2,28+len(js)+len(data))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(data),0x004e4942)+data
 (MODEL/f'{i:03}-{name}.glb').write_bytes(raw)
def air():
 v=[];n=[];u=[];tr=[]
 for j in range(3):
  ys=[-.105,.02,.135];offset=len(v);cnt=56
  for k in range(cnt):
   w=k/(cnt-1);theta=(w-.5)*(2.5+.34*j)+j*.72;rx=.45-.05*j;rz=.26+.03*j;thick=.001+.035*np.sin(np.pi*w)**1.2
   for sign in [-1,1]:
    v.append([(rx+thick*sign)*np.sin(theta),ys[j],(rz+thick*.88*sign)*np.cos(theta)]);n.append([0,1,0]);u.append([w,(j+.5)/3])
   if k:
    a=offset+2*k-2;tr.extend([[a,a+3,a+2],[a,a+1,a+3]])
 arr=np.zeros((12,160,4),dtype=np.uint8);arr[:,:,:3]=[179,212,221];arr[:,:,3]=(np.sin(np.pi*np.linspace(0,1,160))**.8*80)[None,:];pack(48,v,n,u,np.array(tr),arr,.35)
def build(i):
 if i in LEG:
  p=MODEL/f'{i:03}-{NAMES[i-25]}.glb'
  if not p.exists():p.write_bytes(urllib.request.urlopen('https://raw.githubusercontent.com/Llhleo/2n-spatial-world/'+PIN+'/public/assets/'+LEG[i]+'.glb').read())
 elif i==48:air()
 else:
  a,c=refi(i);d,mid,f,b,tex,r,m=sculpt(i,a,c);v,n,u,t=(jelly(a,c) if i==34 else polar(d,mid,f,b,i==37) if i in (33,37) else multi(d,mid,f,b) if i==38 else tess(d,mid,f,b));pack(i,v,n,u,t,tex,r,m)
 print(i,flush=True)
if __name__=='__main__':
 import sys
 for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(25,49)):build(i)
