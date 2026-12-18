"""Independent verification: indexed GLB decoding, submesh-weld topology, CPU z-buffer orthographic pigment comparison."""
from pathlib import Path
import io, json, hashlib, struct, sys, ctypes as c
import numpy as np
from PIL import Image
from svg_raster import raster
import xml.etree.ElementTree as ET
W=480
cptr=c.c_void_p;draw=c.CDLL('./private/raster.so').draw;draw.argtypes=[c.c_int]*3+[cptr]*4+[c.c_int]*2+[cptr]*2+[c.c_int,cptr]
def ptr(*arrays):return [cptr(x.ctypes.data) for x in arrays]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(im):
 a=np.array(im);y,x=np.where(a[:,:,3]>=max(4,a[:,:,3].max()*.12));t=im.crop((x.min(),y.min(),x.max()+1,y.max()+1));t=t.resize(tuple(max(1,round(v*400/max(t.size))) for v in t.size),Image.Resampling.LANCZOS);u=Image.new('RGBA',(420,420));u.paste(t,((420-t.width)//2,(420-t.height)//2));return np.array(u)
def compare(a,b):
 ma=a[:,:,3]>a[:,:,3].max()*.5;mb=b[:,:,3]>b[:,:,3].max()*.5;both=ma&mb
 return dict(silhouette_IoU=round(float(np.sum(both)/(ma|mb).sum()),5),rgb_MAE255=round(float(np.mean(abs(a[both,:3].astype(float)-b[both,:3]))),3),alpha_MAE255=round(float(np.mean(abs(a[both,3].astype(float)-b[both,3]))),3))
def check(path):
 i=int(path.stem[:3]);dat=path.read_bytes();jl=struct.unpack_from('<I',dat,12)[0];j=json.loads(dat[20:20+jl]);b=dat[28+jl:]
 def acc(ix):
  a=j['accessors'][ix];v=j['bufferViews'][a['bufferView']];assert 'byteStride' not in v
  dim={'VEC2':2,'VEC3':3,'SCALAR':1}[a['type']];dt={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
  return np.frombuffer(b,dtype=dt,count=dim*a['count'],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,dim)
 def texture(mat):
  mr=mat['pbrMetallicRoughness'];f=mr.get('baseColorFactor',[1]*4);fac=np.array(f,'f4')
  fac[:3]=np.where(fac[:3]<=.0031308,12.92*fac[:3],1.055*fac[:3]**(1/2.4)-.055)
  if 'baseColorTexture' not in mr:return np.full((1,1,4),255,'u1'),fac
  view=j['bufferViews'][j['images'][j['textures'][mr['baseColorTexture']['index']]['source']]['bufferView']];o=view.get('byteOffset',0);return np.array(Image.open(io.BytesIO(b[o:o+view['byteLength']])).convert('RGBA')),fac
 fr=np.array(([0,1,0] if i in [3,22] else [0,-1,0] if i==5 else [0,0,-1] if i in [7,11] else [0,0,1]));up=np.array([0,0,-1] if i in [3,22] else [0,0,1] if i==5 else [0,1,0]);M=np.array([np.cross(up,fr),up,fr]);records=[];allp=[];top=[]
 for mesh in j['meshes']:
  pp=[];ii=[]
  for prim in mesh['primitives']:
   att=prim['attributes'];pos=acc(att['POSITION']).astype('f8');n=acc(att['NORMAL']).astype('f8');uv=np.ascontiguousarray(acc(att['TEXCOORD_0']),'f4')
   tri=np.ascontiguousarray(acc(prim['indices']).reshape(-1,3),'u4')
   assert np.all(np.isfinite(pos)) and np.all(np.isfinite(n)) and np.max(abs(np.linalg.norm(n,axis=1)-1))<.005 and np.max(tri)<len(pos)
   pos=pos@M.T;ii.append(tri+sum(map(len,pp)));pp.append(pos);allp.append(pos);ma=j['materials'][prim['material']];tex,fac=texture(ma);records.append((pos,tri,uv,tex,fac,ma.get('alphaMode','OPAQUE')=='OPAQUE'))
  pos=np.concatenate(pp);tri=np.concatenate(ii)
  coord,inv=np.unique(np.round(pos/np.max(np.ptp(pos,axis=0)),8),axis=0,return_inverse=True)
  t=inv[tri];e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),axis=1)
  uniq,ct=np.unique(e,axis=0,return_counts=True);deg=np.cross(pos[tri[:,1]]-pos[tri[:,0]],pos[tri[:,2]]-pos[tri[:,0]]);vol=np.sum(np.einsum('ij,ij->i',pos[tri[:,0]],deg))/6;dn=np.linalg.norm(deg,axis=1)/(np.max(np.ptp(pos,0))**2)
  top.append(dict(name=mesh['name'],triangles=len(t),vertices_welded=len(coord),boundary_edges=int(np.sum(ct==1)),nonmanifold_edges=int(np.sum(ct>2)),degenerate_triangles=int(np.sum(dn<1e-12)),signed_volume_positive=bool(vol>0),euler_characteristic=int(len(coord)-len(uniq)+len(t))))
 p=np.concatenate(allp);mn=p.min(0);mx=p.max(0);ext=mx-mn;center=(mn+mx)/2;out=np.zeros((W,W,4),'u1');z=np.full((W,W),-1e30,'f4')
 for pos,tri,uv,tex,fac,opaque in records:
  v=(pos-center)*(W-20)/max(ext[:2]);v[:,1]*=-1;v[:,:2]+=W/2;v=np.ascontiguousarray(v,'f4');tex=np.ascontiguousarray(tex);draw(W,len(v),len(tri),*ptr(v,tri,uv,tex),tex.shape[1],tex.shape[0],*ptr(out,fac),int(opaque),*ptr(z))
 img=Image.fromarray(out);img.save(f'qa/{i}-cpu.png')
 svg=ET.parse(f'private/{i}.svg').getroot()
 for el in list(svg)[-2:]:svg.remove(el)
 imgref=raster(svg,f'private/{i}-gate.png',880);metric=compare(norm(imgref),norm(img))
 if (qa:=Path(f'qa/{i}-albedo.png')).is_file():metric['WebGL_orthographic_crosscheck']=compare(norm(imgref),norm(Image.open(qa).convert('RGBA')))
 result=dict(id=i,name=path.stem[4:],file=str(path),glb_sha256=digest(path),source=f'https://florr.io/petals/{i}.svg',source_sha256=digest(Path(f'private/{i}.svg')),camera={'front':fr.tolist(),'up':up.tolist()},gate1=metric,gate2=dict(meshes=top,depth_to_longest_front_dimension=round(float(ext[2]/max(ext[:2])),5)))
 Path(f'qa/{i}-geometry.json').write_text(json.dumps(result,indent=2));print(i,metric,[(g['boundary_edges'],g['nonmanifold_edges'],g['degenerate_triangles']) for g in top],flush=True)
if __name__=='__main__':
 for p in sorted(Path('models').glob('*.glb')):
  if len(sys.argv)==1 or int(p.stem[:3]) in list(map(int,sys.argv[1:])):check(p)
