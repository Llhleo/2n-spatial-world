#!/usr/bin/env python3
"""Coplanar four-particle edit for the catalog, not the deployed site.
Usage: python coplanar.py BASE_PETAL_CATALOG OUTPUT_DIR
Inputs: pinned 8dbe8204 catalog. NumPy, Pillow and SciPy; no network.
Peas and Ant Egg were formerly a single welded shell. Their four independent
bodies follow measured public icon centers/palette. Grapes and
Blueberries keep their maps with contact rounding confined to crowded faces.
Sand uses rigid per-grain translations: intact cut faces and original normals.
"""
import numpy as np, sys, json,struct,hashlib,io,copy
from pathlib import Path
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
PINS={10:'95a19723c732fef51ae95b55bb7961b4dfbf050e8065f8bc4c2f068321f1fd67',26:'e5e377abac6d64752ac33dc8153064e33064ccbf813d145cde35b89bf775f10f',44:'a9a0b85e5ab8672c1ede0718fee64945fe70be9c8c16ab3a784bb4fc4f6d8b64',51:'0f7edbf320dcbfb43a3750fc79cee1a41db05347803cf13356968e0873ad219b',82:'7af99a961b8108d0c50f554d3fd482bd35ff031646f8830d01a33607f5478b88'}
def glb(data):
 n=struct.unpack_from('<I',data,12)[0];return json.loads(data[20:20+n]),bytearray(data[28+n:])
def write(g,b):
 j=json.dumps(g,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode();j+=b' '*(-len(j)%4);b+=b'\0'*(-len(b)%4)
 return b'glTF'+struct.pack('<IIII',2,28+len(j)+len(b),len(j),0x4e4f534a)+j+struct.pack('<II',len(b),0x004e4942)+b
def acc(g,b,i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dt=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]);k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
 return np.ndarray((a['count'],k),dtype=dt,buffer=b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',k*dt.itemsize),dt.itemsize))
def mid(p):return (p.min(0)+p.max(0))/2
def weld(p):
 return np.unique(np.round(p,7),axis=0,return_inverse=True)
def norm(p,f):
 u,k=weld(p); t=k[f]; x=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]); r=np.zeros_like(u,dtype='f8')
 for j in range(3):np.add.at(r,t[:,j],x)
 return (r/np.maximum(np.linalg.norm(r,axis=1)[:,None],1e-20))[k]
def parts(g,b):
 out=[];pids=[];pri=[]
 for m in g['meshes']:
  i=m['primitives'][0]['attributes']['POSITION']; p=acc(g,b,i); fs=[]
  for q in m['primitives']:
   assert q['attributes']['POSITION']==i
   fs.append(acc(g,b,q['indices']).ravel().reshape(-1,3))
  f=np.concatenate(fs);out.append((p,f));pids.append(i);pri.append(m['primitives'][0])
 if len(out)==4:return [(p,f,i,q,np.arange(len(p))) for (p,f),i,q in zip(out,pids,pri)]
 assert len(out)==1
 p,f=out[0];u,k=weld(p);t=k[f];n,ix=connected_components(coo_matrix((np.ones(t.size),(t.flatten(),t[:,[1,2,0]].flatten())),shape=(len(u),len(u))),directed=False)
 assert n==4,(n,len(u))
 return [(p,f[ix[k[f[:,0]]]==j],pids[0],pri[0],np.flatnonzero(ix[k]==j)) for j in range(4)]
def pack_new(ident,span):
 # Orthographic public icon (labels excluded), Peas 24.286 radius-to-radius
 # across each ball with centers 12.143 from origin. Ant Egg: 40 and 14.286.
 rnorm,cnorm,edge,face,rough={44:(.5,.5,'709d45','8ac255',.59),51:(20/34.286,14.286/34.286,'cfc295','fff0b8',.49)}[ident]
 r=rnorm*span/2;c=cnorm*span/2
 matt={'name':'Wax-pea cuticle' if ident==44 else 'Ant egg chorion','pbrMetallicRoughness':{'roughnessFactor':rough,'metallicFactor':0,'baseColorTexture':{'index':0}}}
 # Ring matches the reference on the crown; the rest is colored living skin,
 # with a mild hilum on the pea and a quiet pinched pole on the egg.
 H,W=512,512;v,u=np.mgrid[0:H,0:W];t=(v+.5)/H*np.pi;ph=(u+.5)/W*2*np.pi
 a=np.sin(t);z=np.cos(t);rim=15.715/24.286 if ident==44 else .8
 s=np.clip((rim-a)*100+.5,0,1)*(z>0);s*=s*(3-2*s)
 col=lambda h:np.array(list(bytes.fromhex(h)),dtype=float)
 facec,edgec=col(face),col(edge);tex=edgec[None,None,:]+(facec-edgec)[None,None,:]*s[:,:,None]
 reverse=np.clip(-z,0,1);light=1+.075*reverse-.050*reverse*np.exp(-((a-.18)/.07)**2)*(ident==44)
 rgb=np.uint8(np.clip(tex*light[:,:,None],0,255));im=io.BytesIO();Image.fromarray(rgb).save(im,format='PNG')
 g={'asset':{'version':'2.0','generator':'2n four-particle atelier'},'scene':0,'scenes':[{'nodes':[0,1,2,3]}],'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],'buffers':[],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':33071}],'materials':[matt],'textures':[{'sampler':0,'source':0}],'images':[]}; b=bytearray()
 def append(x,target=None):
  b.extend(b'\0'*(-len(b)%4));k=len(g['bufferViews']);entry={'buffer':0,'byteOffset':len(b),'byteLength':len(x)};b.extend(x)
  if target:entry['target']=target
  g['bufferViews'].append(entry);return k
 def field(v,typ,kind,dt,target,bb=False):
  v=np.asarray(v,dtype=dt);i=len(g['accessors']);a={'bufferView':append(v.tobytes(),target),'componentType':kind,'type':typ,'count':len(v)}
  if bb:a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
  g['accessors'].append(a);return i
 g['images']=[{'bufferView':append(im.getvalue()),'mimeType':'image/png'}]
 for j,(name,xy) in enumerate(zip(['east','south','west','north'],[(c,0),(0,-c),(-c,0),(0,c)])):
  n=96;rows=48;P=[];U=[];F=[]
  for it in range(rows+1):
   theta=np.pi*it/rows;st=np.sin(theta);ct=np.cos(theta)
   for k in range(n+1):
    f=2*np.pi*k/n; cf=np.cos(f);sf=np.sin(f); dx=st*cf;dy=st*sf;dz=ct
    # Individual subtle attachment indentations on back, no mechanically
    # identical sphere-only particle; edges and leading view stay readable.
    if ident==44:
     scar=np.exp(-(((dx-.12*np.cos(j))/.17)**2+((dy+.11*np.sin(j))/.27)**2));dz*=.99-(.13*scar if ct<0 else 0)
    else:
     sp=dx*np.cos((j+1)*1.15)+dy*np.sin((j+1)*1.15);dz*=.97+.035*sp-(.025*np.exp(-((st/.16)**2)) if ct<0 else 0)
    P.append((xy[0]+r*dx,xy[1]+r*dy,r*dz));U.append((k/n,it/rows))
  for it in range(rows):
   for k in range(n):
    a0=it*(n+1)+k;a1=a0+n+1
    if it>0:F.append((a0,a1,a0+1))
    if it<rows-1:F.append((a1,a1+1,a0+1))
  p=np.asarray(P);f=np.asarray(F);qn=norm(p,f);pa=field(p,'VEC3',5126,'<f4',34962,True);na=field(qn,'VEC3',5126,'<f4',34962);uv=field(U,'VEC2',5126,'<f4',34962);idx=field(f.ravel(),'SCALAR',5123,'<u2',34963)
  g['nodes'].append({'mesh':j,'name':f'{name} '+('pea' if ident==44 else 'egg')});g['meshes'].append({'name':g['nodes'][-1]['name'],'primitives':[{'attributes':{'POSITION':pa,'NORMAL':na,'TEXCOORD_0':uv},'indices':idx,'material':0}]})
 g['buffers']=[{'byteLength':len(b)}];return g,b
def transform(g,b,ident):
 pp=parts(g,b);chunks=[p[inds].copy().astype('f8') for p,f,i,q,inds in pp];center=np.array([mid(p) for p in chunks]);oldcenter=center.copy();center[:,2]=0
 if ident==26:
  # Moving along Z alone restores the jagged overlap of the old layout:
  # Blender BVH reports 571 cross-grain triangle hits there. A small radial
  # shift guarantees clear adjacent bevels without bending or relighting
  # the clean hexagonal faces. This preserves normals, UVs, triangles,
  # bevel geometry and the embedded original pigment texture byte-for-byte.
  origin=(center.min(0)+center.max(0))/2
  center=origin+(center-origin)*1.175
  for (p,f,pi,q,ids),xyz,new,old in zip(pp,chunks,center,oldcenter):
   p[ids]=xyz+(new-old)
  a=g['accessors'][pp[0][2]]
  a.update(min=p.min(0).tolist(),max=p.max(0).tolist())
  g['asset']['generator']='2n rigid coplanar sand'
  return g,b
 # Keep the same outer footprint and cover union of crowded projected circles,
 # but round/compress their adjoining sides. In a halfspace around each center
 # the shell is mathematically separate; no four intersecting duplicate balls.
 origin=(center.min(0)+center.max(0))/2;spread={10:1.06,44:1.06,51:1.15,82:1.06}[ident];center=origin+(center-origin)*spread
 posids=set()
 for j,((p,faces,pi,q,ids),v) in enumerate(zip(pp,chunks)):
  d=v-oldcenter[j];c=center[j];L=np.linalg.norm(d,axis=1);direction=d/np.maximum(L[:,None],1e-16)
  # Deflect the crowded portion smoothly, preserving shoulders facing away.
  # The minimum is a C1 compact-support minimum and bounds every bisector.
  for h,other in enumerate(center):
   if h==j:continue
   delta=other-c;D=np.linalg.norm(delta);axis=delta/D;dot=direction@axis
   H=D*(.5-.0018);cut=np.where(dot>1e-8,H/np.maximum(dot,1e-8),1e30)
   smoothing=D*.11
   m=np.maximum(0,smoothing-np.abs(cut-L));L=np.minimum(L,cut)-m*m/(4*smoothing)
  w=c+direction*L[:,None]
  # Exact depth midpoint, even for species-specific back dimples.
  w[:,2]-=mid(w)[2];p[ids]=w;posids.add(pi)
 for pi in posids:
  p=acc(g,b,pi);a=g['accessors'][pi];a.update(min=p.min(0).tolist(),max=p.max(0).tolist())
 for m in g['meshes']:
  q=m['primitives'][0];p=acc(g,b,q['attributes']['POSITION']);f=np.concatenate([acc(g,b,z['indices']).ravel().reshape(-1,3) for z in m['primitives']]);acc(g,b,q['attributes']['NORMAL'])[:]=norm(p.copy(),f)
 g['asset']['generator']='2n coplanar particle atelier';return g,b
def main():
 root,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
 for i,pin in PINS.items():
  f=next((root/'models').glob(f'{i:03}-*.glb'));data=f.read_bytes();assert hashlib.sha256(data).hexdigest()==pin
  g,b=glb(data)
  if i in (44,51):
   v=acc(g,b,g['meshes'][0]['primitives'][0]['attributes']['POSITION']);g,b=pack_new(i,max(np.ptp(v,axis=0)[:2]))
  g,b=transform(g,b,i);d=write(g,b);(out/f.name).write_bytes(d)
  print(f.name,hashlib.sha256(d).hexdigest())
if __name__=='__main__':main()

