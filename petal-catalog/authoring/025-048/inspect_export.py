"""Independent inspection: parse delivered GLB bytes, weld UV seams, test topology; CPU barycentric projection vs fresh source."""
import ctypes as C,io,json,struct,hashlib,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
ROOT=Path(__file__).resolve().parents[1];EV=ROOT/'evidence'; CACHE=ROOT/'cache'; SIZE=384;FINAL=288
P=C.c_void_p;draw=C.CDLL(str(CACHE/'qa_raster.so')).draw;draw.argtypes=[C.c_int]*3+[P]*4+[C.c_int]*2+[P]*2+[C.c_int]
def norms(im):
 a=np.array(im.getchannel('A'));y,x=np.where(a>max(3,a.max()*.1));r=Image.new('RGBA',(FINAL,FINAL));
 if not len(x):return r
 im=im.crop((x.min(),y.min(),x.max()+1,y.max()+1));dim=tuple(max(1,round(v*(FINAL-20)/max(im.size))) for v in im.size);im=im.resize(dim,Image.Resampling.LANCZOS);r.paste(im,((FINAL-im.width)//2,(FINAL-im.height)//2));return r
def read(path):
 raw=path.read_bytes();jl=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+jl]);b=raw[28+jl:]
 def view(i):
  a=j['bufferViews'][i];o=a.get('byteOffset',0);return b[o:o+a['byteLength']]
 def arr(i):
  ac=j['accessors'][i];assert not j['bufferViews'][ac['bufferView']].get('byteStride');comp={5123:'<u2',5125:'<u4',5126:'<f4'}[ac['componentType']];d={'SCALAR':1,'VEC2':2,'VEC3':3}[ac['type']];return np.frombuffer(view(ac['bufferView']),comp,count=ac['count']*d,offset=ac.get('byteOffset',0)).reshape(-1,d)
 q=j['meshes'][0]['primitives'][0];p,n,uv=[arr(q['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0')];t=arr(q['indices']).reshape(-1,3).astype('uint32');mat=j['materials'][q.get('material',0)];mr=mat['pbrMetallicRoughness'];im=Image.open(io.BytesIO(view(j['images'][j['textures'][mr['baseColorTexture']['index']]['source']]['bufferView']))).convert('RGBA');fac=np.array(mr.get('baseColorFactor',[1]*4),'f4');return p,n,uv,t,np.array(im),fac,mat.get('alphaMode','OPAQUE')=='OPAQUE'
def one(path):
 i=int(path.stem[:3]);p,n,u,t,tex,fac,opaque=read(path);fr=[0,1,0] if i==46 else ([0,0,-1] if i in (26,32,36) else [0,0,1]);up=[0,0,-1] if i==46 else [0,1,0]
 p=p@np.array([np.cross(up,fr),up,fr]).T;ext=np.ptp(p,axis=0);p=(p-(p.min(0)+p.max(0))*.5)/max(ext[:2]);flat,mp=np.unique(np.round(p,7),return_inverse=True,axis=0);tt=mp[t];edges=np.concatenate([tt[:,[0,1]],tt[:,[1,2]],tt[:,[2,0]]]);ue,ct=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True);areas=np.linalg.norm(np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]),axis=1);cc=connected_components(coo_matrix((np.ones(len(ue)),(ue[:,0],ue[:,1])),shape=(len(flat),len(flat))),directed=False,return_labels=False)
 v=p.copy();v[:,:2]*=[SIZE-16,-(SIZE-16)];v[:,:2]+=SIZE*.5;v=v.astype('f4');out=np.zeros((SIZE,SIZE,4),'u1');args=[np.ascontiguousarray(k) for k in [v,t,u,tex,out,fac]];v,t,u,tex,out,fac=args
 ptr=lambda z:P(z.ctypes.data)
 draw(SIZE,len(p),len(t),ptr(v),ptr(t),ptr(u),ptr(tex),tex.shape[1],tex.shape[0],ptr(out),ptr(fac),opaque)
 rendered=norms(Image.fromarray(out));ref=norms(Image.open(CACHE/f'h{i}.png').convert('RGBA'));rendered.save(EV/f'{i}-cpu.png');a=np.asarray(ref).astype(float);b=np.asarray(rendered).astype(float);ma=a[...,3]>a[...,3].max()*.5;mb=b[...,3]>b[...,3].max()*.5;inter=ma&mb;union=ma|mb
 if i!=48:
  iou=float(inter.sum()/union.sum());err=float(np.abs(a[inter,:3]-b[inter,:3]).mean());ae=float(np.abs(a[inter,3]-b[inter,3]).mean())
 else:iou=float(not union.any());err=ae=0
 volume=float(np.sum(p[t[:,0]]*np.cross(p[t[:,1]],p[t[:,2]]))/6);depth=float(ext[2]/max(ext[:2]));non2=int((ct!=2).sum());finite=bool(np.isfinite(n).all() and np.isfinite(p).all() and np.isfinite(u).all())
 cpu=dict(pass_=iou>.960 and err<5 and ae<8, silhouetteIoU=round(iou,5),foregroundRGB_MAE255=round(err,3),foregroundAlpha_MAE255=round(ae,3),sourcePixels=int(ma.sum()),outputPixels=int(mb.sum()),front=fr,up=up)
 geo=dict(pass_=bool(finite and (non2==0 and volume>0 if i!=48 else non2>0) and depth>.025 and not (areas<1e-15).any()),finite=finite,faces=len(t),weldedVertices=len(flat),shells=cc,nonTwoIncidenceEdges=non2,degenerateFaces=int((areas<1e-15).sum()),uniqueDepths=len(np.unique(np.round(p[:,2],4))),depthToSpan=round(depth,4),relativeSignedVolume=round(volume,6))
 info={'id':i,'slug':path.stem[4:],'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'officialSVG':f'https://florr.io/petals/{i}.svg','sourceSHA256':hashlib.sha256((CACHE/f'{i}.svg').read_bytes()).hexdigest(),'icon':cpu,'geometry':geo};(EV/f'analysis-{i}.json').write_text(json.dumps(info,indent=2)); print(i,cpu['pass_'],geo,flush=True)
if __name__=='__main__':
 for path in sorted((ROOT/'models').glob('*.glb')):one(path)
