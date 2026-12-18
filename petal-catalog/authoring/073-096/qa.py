import os,json,base64,sys,mimetypes,time,numpy as np,glob,struct
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse
def align(a):
 ar=np.array(a);y,x=np.where(ar[...,3]>max(10,ar[...,3].max()*.32));a=a.crop((x.min(),y.min(),x.max()+1,y.max()+1));a=a.resize((max(1,round(300*a.width/max(a.size))),max(1,round(300*a.height/max(a.size)))),Image.Resampling.LANCZOS);o=Image.new('RGBA',(320,320));o.paste(a,((320-a.width)//2,(320-a.height)//2));return np.float32(o)
def metric(n,d):
 a=align(Image.open(f'sources/{n}-face.png').convert('RGBA'));b=align(Image.open(d/'albedo.png').convert('RGBA'));cut=max(8,float(np.percentile(a[:,:,3][a[:,:,3]>0],95))*.35);ma=a[...,3]>cut;mb=b[...,3]>cut;u=ma|mb;i=ma&mb
 return dict(iou=round(float(i.sum()/u.sum()),5),sharedAlphaThreshold255=round(cut,2),softAlphaIoU=round(float(np.minimum(a[:,:,3],b[:,:,3]).sum()/np.maximum(a[:,:,3],b[:,:,3]).sum()),5),overlapRGBmae255=round(float(np.abs(a[:,:,:3]-b[:,:,:3])[i].mean()),3),overlapAlphaMAE255=round(float(np.abs(a[:,:,3]-b[:,:,3])[i].mean()),3),sourcePeakAlpha=int(a[:,:,3].max()),glbPeakAlpha=int(b[:,:,3].max()))
def topog(path):
 b=path.read_bytes();sl=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+sl]);blob=b[sl+28:]
 def get(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];off=v.get('byteOffset',0)+a.get('byteOffset',0);c={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']];dt=np.dtype({5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]);return np.ndarray((a['count'],c),dt,blob,off,strides=(v.get('byteStride',c*dt.itemsize),dt.itemsize))
 arr=[]
 for m in j['meshes']:
  for pr in m['primitives']:
   p=get(pr['attributes']['POSITION']);f=get(pr['indices']).reshape(-1,3);nor=get(pr['attributes']['NORMAL']);uv=get(pr['attributes']['TEXCOORD_0']);uu,rev=np.unique(np.round(p,7),axis=0,return_inverse=True);f2=rev[f];e=np.vstack([f2[:,[0,1]],f2[:,[1,2]],f2[:,[2,0]]]);_,cnt=np.unique(np.sort(e,axis=1),axis=0,return_counts=True);area=np.linalg.norm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]),axis=1);assert np.isfinite(p).all() and np.isfinite(nor).all() and np.isfinite(uv).all();se=np.sort(e,axis=1);sg=np.where(e[:,0]<e[:,1],1,-1);_,inv=np.unique(se,axis=0,return_inverse=True)
   arr.append(dict(name=m.get('name'),vertices=len(p),triangles=len(f),weldedBoundaryEdges=int((cnt==1).sum()),nonManifoldEdges=int((cnt>2).sum()),orientationDefects=int((np.bincount(inv,weights=sg)!=0).sum()),degenerateFaces=int((area<1e-11).sum()),extents=[round(float(k),6) for k in np.ptp(p,axis=0)]))
 return arr,j['extras']
def summary(n,d):
 keys=['albedo','lit','quarter','side','back','rear'];o=Image.new('RGB',(7*178,207),'#727f8b');draw=ImageDraw.Draw(o)
 for j,k in enumerate(['ORIGINAL']+keys):
  im=Image.open(f'sources/{n}-face.png' if j==0 else d/(k+'.png')).convert('RGBA')
  if j==0:
   im=im.crop(im.getbbox());im.thumbnail((143,143))
  else:im.thumbnail((178,178))
  x=j*178+(178-im.width)//2;y=(178-im.height)//2;o.paste(im,(x,y),im);draw.text((j*178+7,182),k,fill='white')
 o.save(d/'contact.jpg',quality=91)
if __name__=='__main__':
 with sync_playwright() as pp:
  B=pp.chromium.launch(executable_path=os.environ.get('CHROME_BIN','/usr/bin/chromium'),args=['--no-sandbox','--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage']);p=B.new_page();p.set_default_timeout(60000)
  def route(rt):
   path=urlparse(rt.request.url).path; f=Path(os.environ.get('THREE_DIR','node_modules/three'),path[7:]) if path.startswith('/three/') else Path(path.lstrip('/'));rt.fulfill(path=f,content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream') if f.is_file() else rt.fulfill(status=404,body='missing '+str(f))
  p.route('**/*',route);p.on('pageerror',lambda x:print(x,flush=True));p.goto('http://catalog.local/authoring/qa.html');p.wait_for_function('window.ok')
  for it in sys.argv[1:]:
   n='94_9' if it=='94_9' else int(it)
   files=glob.glob('variants/094-unique-mjolnir.glb' if n=='94_9' else f'models/{n:03d}-*.glb')
   if not files:continue
   f=Path(files[0]);d=Path('evidence/094-unique' if n=='94_9' else f'evidence/{n:03d}');d.mkdir(exist_ok=True);rr=p.evaluate('(s)=>window.run(s)','/'+str(f));frames=rr.pop('frames')
   for k,v in frames.items():(d/(k+'.png')).write_bytes(base64.b64decode(v))
   top,spec=topog(f);o={'species':spec,'modelSha256':__import__('hashlib').sha256(f.read_bytes()).hexdigest(),'G1_independent_inkscape_vs_native_unlit':metric(n,d),'G2_geometry_multiview':top,'G3_native_GLTFLoader':rr};(d/'gates.json').write_text(json.dumps(o,indent=2));summary(n,d);print(n,o['G1_independent_inkscape_vs_native_unlit'],[(t['weldedBoundaryEdges'],t['nonManifoldEdges'],t['orientationDefects'],t['degenerateFaces'])for t in top],flush=True)
