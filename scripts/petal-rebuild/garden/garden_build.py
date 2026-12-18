"""Rebuild four low-poly Florr garden objects. Python 3 + numpy/scipy/Pillow/contourpy, Inkscape.
Usage: python garden_build.py. Downloads the four hash-pinned SVGs when refs/ is absent.
Art: florr.io official card SVGs, excluding label glyphs. No icon bitmap card/billboard is used.
"""
import hashlib, io, json, os, struct, subprocess, sys, urllib.request
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
import contourpy
from scipy.ndimage import distance_transform_edt as edt, map_coordinates, gaussian_filter
from scipy.spatial import Delaunay
from PIL import Image
ROOT=Path(__file__).resolve().parent
DETAIL='--companion' in sys.argv
RES=1024 if DETAIL else 512
REF=ROOT/'refs';OUT=ROOT/('companion' if DETAIL else 'deliver')
REF.mkdir(exist_ok=True);OUT.mkdir(exist_ok=True)
SPEC={
'clover':(46,'fa05bfdb7d34ff17d1b864b565a63f310bf16692e95bc79e978c07f82669876d',.15012,[0,1,0],[0,0,-1],.66),
'leaf':(22,'b2f18380d888f96148a4e5717a39a96c2e20c0ce919dadf5610dc38a78cfc337',.08016,[0,1,0],[0,0,-1],.63),
'goldenleaf':(97,'965d307207b931ca2554c3c35caa1eceb5e18b4e3d53091f60bc1165b83e9949',.11391,[0,0,-1],[0,1,0],.43),
'rose':(5,'56bb84c446b0e7b5e35c6c4dfbfd6a70a1ff94f3506f32763671c2c74318ac8e',.27015,[0,-1,0],[0,0,1],.49)}
def official_art(k):
 id,expected,*_=SPEC[k]; src=REF/f'{id}.svg'
 if not src.exists():src.write_bytes(urllib.request.urlopen(f'https://florr.io/petals/{id}.svg',timeout=30).read())
 assert hashlib.sha256(src.read_bytes()).hexdigest()==expected,'The upstream artwork has changed; inspect and update pins rather than silently rebuilding.'
 s=ET.parse(src).getroot()
 for el in list(s):
  if el.get('fill') in ('#fff','none'):s.remove(el)
 # Set an isolated viewport around object art, then rasterize fixed-resolution with documented renderer.
 ET.register_namespace('','http://www.w3.org/2000/svg')
 svg=REF/f'{k}.art.svg';ET.ElementTree(s).write(svg)
 f=REF/f'{k}.raw.png'; subprocess.run(['inkscape',str(svg),'-D','-w',('1536' if DETAIL else '1024'),'-o',str(f)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 im=Image.open(f).convert('RGBA');im=im.crop(im.getbbox())
 im.thumbnail((int(RES*61/64),int(RES*61/64)),Image.Resampling.LANCZOS)
 ret=Image.new('RGBA',(RES,RES));ret.paste(im,((RES-im.width)//2,(RES-im.height)//2));ret.save(REF/(k+('.detail' if DETAIL else '')+'.png'))
 return np.array(ret)
def rg(data):return np.asarray(data,dtype='<f4')
def pack(k,p,n,uv,tri,im):
 views=[];acc=[];b=bytearray()
 def write(data,target=None):
  while len(b)%4:b.append(0)
  v={'buffer':0,'byteOffset':len(b),'byteLength':len(data)}
  if target:v['target']=target
  b.extend(data);views.append(v);return len(views)-1
 def attribute(arr,t,component,idx=False,bounds=False):
  a={'bufferView':write(arr.tobytes(),34963 if idx else 34962),'componentType':component,'count':len(arr),'type':t}
  if bounds:a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
  acc.append(a);return len(acc)-1
 pidx=attribute(rg(p),'VEC3',5126,bounds=True);nidx=attribute(rg(n),'VEC3',5126);uidx=attribute(rg(uv),'VEC2',5126)
 iidx=attribute(np.asarray(tri,dtype='<u2').ravel(),'SCALAR',5123,idx=True)
 f=io.BytesIO();im.save(f,format='PNG',compress_level=9);imgidx=write(f.getvalue())
 while len(b)%4:b.append(0)
 j={'asset':{'version':'2.0','generator':'Garden icon sculpture v1'},'scene':0,'scenes':[{'nodes':[0]}],
 'nodes':[{'mesh':0,'name':k}],'meshes':[{'name':k,'primitives':[{'attributes':{'POSITION':pidx,'NORMAL':nidx,'TEXCOORD_0':uidx},'indices':iidx,'material':0}]}],
 'materials':[{'name':k+' | satin','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':.12 if k=='goldenleaf' else 0,'roughnessFactor':SPEC[k][-1]}}],
 'textures':[{'sampler':0,'source':0}],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],
 'images':[{'bufferView':imgidx,'mimeType':'image/png'}],'buffers':[{'byteLength':len(b)}],'bufferViews':views,'accessors':acc}
 j=json.dumps(j,separators=(',',':')).encode();j+=b' '*(-len(j)%4);data=struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(b),len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b
 (OUT/(k+'.glb')).write_bytes(data)
def build(k):
 a=official_art(k)
 mask=a[:,:,3]>127; dist=edt(mask)-edt(~mask); nrow,ncol=np.nonzero(mask);span=max(np.ptp(nrow)+1,np.ptp(ncol)+1)
 iso=contourpy.contour_generator(z=np.pad(a[:,:,3].astype(float),0)).lines(127.5)
 assert len(iso)==1,(k,len(iso))
 path=iso[0];D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; ds=np.arange(0,D[-1],4. if DETAIL else 3.)
 # Dense closed outline (texel precision). Interior: calm regular triangular lattice, no generated bumps/noise.
 border=np.column_stack([np.interp(ds,D,path[:,i]) for i in [0,1]])
 def sample(img,v):return map_coordinates(img,[v[:,1],v[:,0]],order=1,mode='nearest')
 dx,dy=(10,9) if DETAIL else (8,7);xx,yy=np.meshgrid(np.arange(1,RES+1,dx),np.arange(1,RES+1,dy)); lattice=np.c_[xx.ravel()+((yy.ravel()//dy)%2)*(dx/2),yy.ravel()]
 inside=lattice[sample(dist,lattice)>3.5]
 for it in range(16):
  nb=len(border); verts=np.r_[border,inside]; t=Delaunay(verts).simplices
  e=set(tuple(sorted(x)) for x in np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]))
  miss=[i for i in range(nb) if tuple(sorted((i,(i+1)%nb))) not in e]
  if not miss:break
  m=set(miss);border=np.array([v for i,x in enumerate(border) for v in ([x,(x+border[(i+1)%nb])/2] if i in m else [x])])
 else:raise ValueError('unconstrained border')
 # classify via ordered chain: as all edges exist, flood fill exterior without raster centroid ambiguity.
 from collections import defaultdict
 adj=defaultdict(list)
 for ix,tt in enumerate(t):
  for i in range(3):adj[tuple(sorted([tt[i],tt[(i+1)%3]]))].append(ix)
 fence={tuple(sorted([i,(i+1)%nb])) for i in range(nb)}
 bfs=[s[0] for e,s in adj.items() if len(s)==1 and e not in fence]; exterior=set(bfs)
 while bfs:
  ix=bfs.pop();tt=t[ix]
  for i in range(3):
   e=tuple(sorted([tt[i],tt[(i+1)%3]]))
   if e in fence:continue
   for ni in adj[e]:
    if ni not in exterior:exterior.add(ni);bfs.append(ni)
 t=t[[i not in exterior for i in range(len(t))]]
 pos=(verts-(RES-1)*.5)/span;pos[:,1]*=-1;x,y=pos.T
 dd=np.maximum(0,sample(dist,verts)/span);dd[:nb]=0.
 zrel=sample(gaussian_filter((a[:,:,0]> (120 if k=='rose' else (210 if k=='goldenleaf' else 51))).astype(float)*(a[:,:,3]/255),3.0*(RES/512)),verts)
 if k in ('leaf','goldenleaf'):
  u=.54*x+.84*y;w=-.84*x+.54*y
  # Longitudinal S-curl, transverse fold, and narrow raised midrib at the official dark mark.
  mid=.072*np.sin(5.2*u)+.13*u*w-.065*w*w
  h=.043+.05*(1-np.exp(-dd/.095))
  lift=.018*(1-zrel)*np.clip(dd/.065,0,1)+.014*np.exp(-((w+.015)/.075)**2)
  lip=.036
 elif k=='clover':
  r=np.hypot(x,y);ang=np.arctan2(y,x)
  # Each of the three lobes beds into the junction, curls outward, and swells from its own outline.
  mid=.050*np.sin(3*ang+.23)*r+.28*r*r-.045
  h=.035+.081*(1-np.exp(-dd/.10))
  lift=.022*zrel;lip=.047
 else:
  # Original Rose is not a garden rosette: a circular pink bead with a smaller disc inset into a dark rim.
  r=np.hypot(x,y);mid=.009*y-.012*r*r
  h=.152*np.sqrt(np.maximum(0,1-(r/.506)**2))+.017
  facecolor=sample(gaussian_filter((a[:,:,0]>231).astype(float)*(a[:,:,3]/255),3.0*(RES/512)),verts)
  lift=.018*facecolor;lip=.04
 # A curved bevel around the complete perimeter tapers both surfaces to one welded edge.
 q=np.clip(dd/lip,0,1);bevel=np.sqrt(np.maximum(0,2*q-q*q))
 zf=mid+(h+lift)*bevel;zb=mid-(h*.67)*bevel
 nf=len(verts);p=np.r_[np.c_[pos,zf],np.c_[pos[nb:],zb[nb:]]];idx=np.arange(nf);idx[nb:]+=nf-nb
 # SciPy CCW in image coordinates; image y inverted. Reverse to give front triangles positive z.
 tris=np.r_[t[:,::-1],idx[t]]
 assert len(p)<45000 and len(tris)<40000 and len(np.unique(tris))==len(p)
 normals=np.zeros_like(p);face=np.cross(p[tris[:,1]]-p[tris[:,0]],p[tris[:,2]]-p[tris[:,0]])
 for i in range(3):np.add.at(normals,tris[:,i],face)
 normals/=np.linalg.norm(normals,axis=1)[:,None]
 assert np.min(np.linalg.norm(face,axis=1))>1e-13
 front=np.array(SPEC[k][3]);up=np.array(SPEC[k][4]);basis=np.array([np.cross(up,front),up,front]);p=(p@basis)*SPEC[k][2];normals=normals@basis
 # Dilation beyond the geometric cut line prevents white/black halos during filtering. The entire GLB is opaque.
 _,nearest=edt(~mask,return_indices=True);rgb=a[nearest[0],nearest[1],:3]
 uv=(np.r_[verts,verts[nb:]]+.5)/RES
 pack(k,p,normals,uv,tris,Image.fromarray(rgb.astype('uint8'),'RGB'))
 # Topological tests: closed, exactly 2 triangles along each undirected edge, consistent winding and positive volume.
 edges=np.concatenate([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]])
 u,c=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True);assert np.all(c==2)
 assert len(np.unique(edges,axis=0))==len(edges)
 assert np.sum(p[tris[:,0]]*np.cross(p[tris[:,1]],p[tris[:,2]]))/6>0
 return {'vertices':len(p),'triangles':len(tris),'width_height_depth':np.round(np.ptp(p@basis.T,axis=0),6).tolist(),'depthRatio':float(np.ptp(p@basis.T,axis=0)[2]/np.max(np.ptp(p@basis.T,axis=0)[:2])),'sha256':hashlib.sha256((OUT/(k+'.glb')).read_bytes()).hexdigest(),'source':'https://florr.io/petals/%s.svg'%SPEC[k][0],'sourceSHA256':SPEC[k][1],'gltfBytes':(OUT/(k+'.glb')).stat().st_size,'closedOrientedMesh':True}
if __name__=='__main__':
 report={k:build(k) for k in SPEC if not DETAIL or k!='leaf'};(ROOT/('companion_measurements.json' if DETAIL else 'measurements.json')).write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
