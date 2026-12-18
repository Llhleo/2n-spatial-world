"""Rebuild seven Florr icon sculptures; run against the original 2n repository.
Requires numpy, scipy, Pillow, VTK, system librsvg >=2.48 and libcairo.
python build.py /path/to/original/2n-spatial-world OUTPUT_DIR
Units, center and feature-face axes follow the existing model in each slot.
Source SVGs are read as measured profiles and colors; no caption geometry is used.
"""
from pathlib import Path
import os
import sys, struct, json, hashlib, ctypes as C, io, tempfile
from xml.etree import ElementTree as ET
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import vtk
from vtk.util.numpy_support import numpy_to_vtk, vtk_to_numpy
HERE=Path(__file__).resolve().parent
REF=Path(os.environ.get('FLORR_PETAL_REFERENCES',HERE/'.refs'))
ID={'cactus':11,'sand':26,'stick':45,'pincer':27,'iris':7,'starfish':31,'shell':36}
F={'cactus':-1,'sand':-1,'stick':1,'pincer':1,'iris':-1,'starfish':1,'shell':-1}
N=156 # contour/relief field in pixels
T=512 # each chart has mipmap-safe edge dilation
def fn(lib,n,ret,*args):
 f=getattr(lib,n); f.argtypes=list(args); f.restype=ret;return f
r=C.CDLL('librsvg-2.so.2');a=C.CDLL('libcairo.so.2');g=C.CDLL('libgobject-2.0.so.0')
p,i,s=C.c_void_p,C.c_int,C.c_char_p
op=fn(r,'rsvg_handle_new_from_data',p,s,C.c_size_t,p); create=fn(a,'cairo_image_surface_create',p,i,i,i);create_ct=fn(a,'cairo_create',p,p);draw=fn(r,'rsvg_handle_render_cairo',i,p,p);save=fn(a,'cairo_surface_write_to_png',i,p,s)
drop_r=fn(g,'g_object_unref',None,p);drop_c=fn(a,'cairo_destroy',None,p);drop_s=fn(a,'cairo_surface_destroy',None,p)
def paint(name,which=None,box=None,edge=960):
 root=ET.parse(REF/(name+'.svg')).getroot(); art=list(root)[:-2]
 for child in list(root):root.remove(child)
 for k,child in enumerate(art):
  if which is None or k in which:root.append(child)
 if box is not None:root.set('viewBox',' '.join(str(v*110/960) for v in (box[0],box[1],box[2]-box[0],box[3]-box[1])))
 root.set('width',str(edge));root.set('height',str(edge));data=ET.tostring(root)
 h=op(data,len(data),None);sf=create(0,edge,edge);cr=create_ct(sf)
 with tempfile.NamedTemporaryFile(suffix='.png') as tmp:
  assert draw(h,cr) and not save(sf,tmp.name.encode());out=Image.open(tmp.name).convert('RGBA')
 drop_c(cr);drop_s(sf);drop_r(h);return out
def sample(img,size,box):
 return img.resize((size,size),Image.Resampling.LANCZOS,box)
def bbox(im):
 x,y,X,Y=im.getbbox();c=np.array([(X+x)/2,(Y+y)/2]);w=max(X-x,Y-y)*1.065
 return tuple((*(c-w/2),*(c+w/2)))
def solid_rgb(im):
 rgba=np.array(im); valid=rgba[:,:,3]>245
 jj,ii=ndi.distance_transform_edt(~valid,return_distances=False,return_indices=True)
 return rgba[jj,ii,:3]
def smooth(x,sigma=1):return ndi.gaussian_filter(x.astype('f4'),sigma)
def glb_read(path):
 data=path.read_bytes();n=struct.unpack_from('<I',data,12)[0];j=json.loads(data[20:20+n]);return j,data[28+n:]
def glb_write(path,P,I,U,V,im,name,ref,old):
 chunks=bytearray();views=[];acc=[]
 def append(data,target=None):
  chunks.extend(b'\0'*(-len(chunks)%4));v=dict(buffer=0,byteOffset=len(chunks),byteLength=len(data));chunks.extend(data)
  if target:v['target']=target
  views.append(v);return len(views)-1
 def arr(data,typ,ct,tgt,limits=False):
  v=append(data.tobytes(),tgt);x=dict(bufferView=v,componentType=ct,count=len(data),type=typ)
  if limits:x.update(min=data.min(0).tolist(),max=data.max(0).tolist())
  acc.append(x);return len(acc)-1
 assert len(P)<65535
 pos=arr(P.astype('<f4'),'VEC3',5126,34962,True);nor=arr(V.astype('<f4'),'VEC3',5126,34962);uv=arr(U.astype('<f4'),'VEC2',5126,34962);ix=arr(I.reshape(-1).astype('<u2'),'SCALAR',5123,34963)
 blob=io.BytesIO();im.save(blob,'PNG',optimize=True);tex=append(blob.getvalue());j={'asset':{'version':'2.0','generator':'2n / profiled relief sculpture','extras':{'source':f'https://florr.io/petals/{ID[name]}.svg','sourceSha256':ref,'originalModelSha256':old}},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':name,'mesh':0}],'meshes':[{'name':name,'primitives':[{'attributes':{'POSITION':pos,'NORMAL':nor,'TEXCOORD_0':uv},'indices':ix,'material':0}]}],'materials':[{'name':name+' / original pigment','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'roughnessFactor':{'iris':.53,'pincer':.49,'shell':.61}.get(name,.76),'metallicFactor':0}}],'textures':[{'source':0}],'images':[{'bufferView':tex,'mimeType':'image/png'}],'buffers':[{'byteLength':len(chunks)}],'bufferViews':views,'accessors':acc}
 js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4);chunks+=b'\0'*(-len(chunks)%4);data=b'glTF'+struct.pack('<III4s',2,28+len(js)+len(chunks),len(js),b'JSON')+js+struct.pack('<I4s',len(chunks),b'BIN\0')+chunks
 path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
def sculpt(name,layer,refbox,whole,near=False):
 im=whole if layer is None else paint(name,[2*layer,2*layer+1]);bbox1=bbox(im);A=np.array(sample(im,N,bbox1))[:,:,3]/255;mask=A>.5
 d=smooth(ndi.distance_transform_edt(mask)-ndi.distance_transform_edt(~mask),.88)+(A-.5)*.24
 y,x=np.mgrid[:N,:N]; X=(x-(N-1)/2)/N;Y=(y-(N-1)/2)/N
 m=np.maximum(d,0)/max(1,d.max());cap=np.sqrt(np.maximum(0,2*m-m*m))
 def pattern(k):
  return smooth(np.array(sample(paint(name,k),N,bbox1))[:,:,3]/255,1.05)
 # Front and back are independent surfaces; all details below change actual vertex height.
 if name=='cactus':
  ro=np.hypot(X,Y);ang=np.arctan2(Y,X);rib=np.cos(8*ang)*np.clip((ro-.21)*8,0,1)
  h=.132*(np.clip(1-(ro/.51)**2,0,1)**.65)*cap**.2 + .034*pattern([2]) +.019*rib*cap; b=.115*cap
 elif name=='iris':
  h=.315*cap+.024*pattern([1]);b=.293*cap
 elif name=='shell':
  lines=pattern([2,3,4,5]);h=.176*cap*(1+.36*X)-.038*lines*cap; b=.062*cap*(1+.24*X)
 elif name=='starfish':
  h=.122*cap*(1+.18*Y)+.035*pattern([4,5,6])*cap; b=.081*cap
 elif name=='pincer':
  h=.126*cap**1.22;b=.095*cap**1.22
 elif name=='stick':
  h=.115*cap*(1+.22*Y);b=.091*cap*(1+.16*Y)
 else: # Four independent beveled hexagonal crystals; never weld their center gap.
  h=(.10*np.minimum(1,m*4.8)+.079*m);b=.125*np.minimum(1,m*3)+.028*m
 if name=='sand':
  offset=([.022,-.075,.055,-.014][layer] + .056*X-.025*Y)
 elif name=='stick':offset=.042*(X*X*5-Y*.52)*cap
 elif name=='starfish':offset=.04*((Y+.05)**2*5-.19)*cap
 elif name=='shell':offset=.031*X*cap
 elif name=='pincer':offset=.050*(Y+.14)*cap
 else:offset=0.
 # Implicit profile with compact rounded edge. Smooth min removes the hard intersection
 # where the face guard becomes the narrow colored edge band.
 zmax=int(np.ceil(N*(max(np.max(h+offset),np.max(b-offset))+.038)))
 z=np.arange(-zmax,zmax+1,dtype='f4')[:,None,None]
 f1=N*(h+offset+.004)-z;f2=z+N*(b-offset+.004);field=np.minimum(d,np.minimum(f1,f2)).astype('f4')
 img=vtk.vtkImageData();img.SetDimensions(N,N,len(z));img.GetPointData().SetScalars(numpy_to_vtk(field.ravel(),deep=True))
 mc=vtk.vtkFlyingEdges3D();mc.SetInputData(img);mc.SetValue(0,0);mc.ComputeNormalsOff();mc.Update()
 dec=vtk.vtkQuadricDecimation();dec.SetInputConnection(mc.GetOutputPort());dec.SetTargetReduction(max(0.,1-((3900 if near else 1800) if name=='sand' else (11000 if near else 5000))/mc.GetOutput().GetNumberOfCells()));dec.SetVolumePreservation(True);dec.Update()
 pd=dec.GetOutput();pts=vtk_to_numpy(pd.GetPoints().GetData()).astype(float);fc=vtk_to_numpy(pd.GetPolys().GetConnectivityArray()).reshape(-1,3).copy();pts[:,2]-=zmax
 # Convert raster right/down/viewer to glTF right/up/front (including reflection of front projection for -Z assets).
 sign=F[name];sw=(bbox1[2]-bbox1[0])/(refbox[2]-refbox[0]);ox=(bbox1[0]-refbox[0])/(refbox[2]-refbox[0]);oy=(bbox1[1]-refbox[1])/(refbox[2]-refbox[0])
 p3=pts.copy();u=(pts[:,:2]+.5)/N;p3[:,0]=sign*((u[:,0]*sw+ox)-.5);p3[:,1]=.5-(u[:,1]*sw+oy);p3[:,2]=sign*pts[:,2]/N*sw
 # Clear winding ambiguity in transformed coordinate system.
 volume=np.einsum('ij,ij->i',p3[fc[:,0]],np.cross(p3[fc[:,1]],p3[fc[:,2]])).sum()/6
 if volume<0:fc=fc[:,[0,2,1]]
 nv=np.cross(p3[fc[:,1]]-p3[fc[:,0]],p3[fc[:,2]]-p3[fc[:,0]])
 good=np.linalg.norm(nv,axis=1)>1e-12;fc=fc[good];nv=nv[good]
 vn=np.zeros_like(p3)
 for k in range(3):np.add.at(vn,fc[:,k],nv)
 vn/=np.maximum(1e-20,np.linalg.norm(vn,axis=1))[:,None]
 # Each closed body has one full-color face and one independently pigmented underside.
 hi=paint(name,None if layer is None else [2*layer,2*layer+1],box=bbox1,edge=T) if near else sample(im,T,bbox1);front=solid_rgb(hi)
 body=front[T//2,T//2,:].astype(float)
 if name=='cactus':body=np.array([55,172,82])
 elif name=='starfish':body=np.array([191,86,76])
 elif name=='shell':body=np.array([227,197,122])
 elif name=='iris':body=np.array([167,96,177])
 else:body=np.median(front.reshape(-1,3),axis=0)
 rim=ndi.distance_transform_edt(np.array(sample(im,T,bbox1))[:,:,3]>180)/T;rr=np.clip(rim/.10,0,1)[...,None]
 back=np.rint(front*(1-rr)+body*rr).clip(0,255).astype('uint8')
 tw=2 if name=='sand' else 1;tx=(layer%2 if layer is not None else 0);ty=(layer//2 if layer is not None else 0);atlasFront=Image.fromarray(front);atlasBack=Image.fromarray(back)
 # Duplicate chart-seam vertices only, preserving smoothed volume normals. Clamp UVs into the padded tile.
 isback=nv[:,2]*sign<-.000000001
 chart=np.repeat(isback,3).astype('i8');key=fc.ravel()+chart*len(p3);unique,ix=np.unique(key,return_inverse=True);idx=unique%len(p3);bc=unique//len(p3)
 uv=u[idx].copy();uv[:,0]=(tx+uv[:,0])/tw;uv[:,1]=(ty+uv[:,1]+bc*tw)/(tw*2)
 return p3[idx],ix.reshape(-1,3),uv,vn[idx],(tx,ty,atlasFront,atlasBack)
def main(repo,out,mode='both',selection=None):
 global N,T
 if mode=='both':
  main(repo,out,'ground',selection);main(repo,out,'near',selection);return
 near=(mode=='near')
 for name in ID:
  if selection and name not in selection:continue
  if near and name in ('stick','pincer'):continue
  N=174 if near else 156
  T=(768 if name=='sand' else 1024) if near else 512
  ref=hashlib.sha256((REF/(name+'.svg')).read_bytes()).hexdigest()
  if ref!=json.loads((HERE/'references.json').read_text())[name]['sha256']:raise ValueError(f'{name}: source hash mismatch')
  src=paint(name);bb=bbox(src);n=2 if name=='sand' else 1
  atlas=Image.new('RGB',(T*n,T*n*2))
  V=[];U=[];P=[];I=[];off=0
  for k in (range(4) if name=='sand' else [None]):
   p3,fc,u,v,(x,y,tex,back)=sculpt(name,k,bb,src,near);P.append(p3);I.append(fc+off);off+=len(p3);U.append(u);V.append(v);atlas.paste(tex,(x*T,y*T));atlas.paste(back,(x*T,(y+n)*T))
  p3,fc,u,v=[np.concatenate(t) for t in (P,I,U,V)];j0=-1
  for path in sorted((repo/'public/assets').glob('*/'+name+'.glb')):
   if (path.parent.name=='companion-display')!=near:continue
   j,b=glb_read(path);ap=j['accessors'][j['meshes'][0]['primitives'][0]['attributes']['POSITION']];mn,mx=np.array(ap['min']),np.array(ap['max'])
   # Highest in-plane span, independently for each original file. No broken Sand outlier is reintroduced.
   size=max((mx-mn)[:2]);cen=(mx+mn)/2;cen[2]=0 if name=='sand' else cen[2]
   ns=p3*(size/max(np.ptp(p3,axis=0)[:2]));ns-=.5*(ns.max(0)+ns.min(0));ns+=cen
   dest=out/path.relative_to(repo);glb_write(dest,ns,fc,u,v,atlas,name,ref,hashlib.sha256(path.read_bytes()).hexdigest());print(dest.relative_to(out),len(fc),dest.stat().st_size,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 else 'both',set(sys.argv[4:]))
