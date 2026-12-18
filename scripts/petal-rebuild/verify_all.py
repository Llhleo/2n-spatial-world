import json,struct,subprocess,sys,hashlib,io
from pathlib import Path
import numpy as np
from PIL import Image
def read(blob):
  assert struct.unpack_from('<4sII',blob)==(b'glTF',2,len(blob))
  size,kind=struct.unpack_from('<I4s',blob,12)
  assert kind==b"JSON"
  g=json.loads(blob[20:20+size]); n,binkind=struct.unpack_from('<I4s',blob,20+size)
  assert binkind==b'BIN\0'
  assert len(g['meshes'])==len(g['nodes'])==len(g['meshes'][0]['primitives'])==1
  assert not g.get('extensionsRequired') and g['nodes'][0].get('mesh')==0
  p=g['meshes'][0]['primitives'][0]
  assert not p.get('extensions') and p.get('mode',4)==4
  bin=memoryview(blob)[28+size:28+size+n]
  def array(i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]
    dt=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']])
    w={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
    return np.ndarray((a['count'],w),dt,bin,v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride',w*dt.itemsize),dt.itemsize))
  pos=array(p['attributes']['POSITION'])
  normal=array(p['attributes']['NORMAL'])
  uv=array(p['attributes']['TEXCOORD_0'])
  idx=array(p['indices']).flatten()
  m=g['materials'][p['material']]['pbrMetallicRoughness']
  im=g['images'][g['textures'][m['baseColorTexture']['index']]['source']]
  assert 'uri' not in im and im['mimeType'] in {'image/jpeg','image/png'}
  assert {'bufferView'}<=im.keys()
  imview=g['bufferViews'][im['bufferView']]
  beginning=imview.get('byteOffset',0)
  with Image.open(io.BytesIO(bin[beginning:beginning+imview['byteLength']])) as img:
    texture=list(img.size); img.verify()
  assert np.isfinite(pos).all() and np.isfinite(normal).all() and np.isfinite(uv).all()
  assert len(idx)>0 and len(idx)%3==0 and idx.max()<len(pos)
  assert len(pos)==len(normal)==len(uv)
  return dict(bytes=len(blob),texture=texture,sha256=hashlib.sha256(blob).hexdigest(),vertices=len(pos),faces=len(idx)//3,extent=np.ptp(pos,axis=0).tolist(),center=((pos.max(axis=0)+pos.min(axis=0))/2).tolist())
def git(*args):
  return subprocess.check_output(['git',*args])
paths=[x for x in git('ls-files','public/assets/*-petals/*.glb','public/assets/companion-display/*.glb').decode().splitlines()]
assert len(paths)==34,paths
ds={}
for path in paths:
  old=git('show','b2fa143:'+path); new=Path(path).read_bytes()
  if old==new:
    print(f'PENDING {path}',file=sys.stderr)
    continue
  try:
    a,b=read(old),read(new)
    assert min(b['extent']) > .025*max(b['extent'])
    name=Path(path).stem
    # Old multi-view depth can carry an off-origin bias; check in-plane only.
    depth_axis=1 if name in {'rose','clover','leaf'} else 2
    center_diff=np.delete(np.subtract(a['center'],b['center']),depth_axis)
    assert np.max(np.abs(center_diff))<.25*max(a['extent']), (a['center'],b['center'])
    s=max(b['extent'])/max(a['extent'])
    assert .7<s<1.35, s
    if 'garden-petals' in path: assert b['vertices']<45000 and b['faces']<40000 and b['bytes']<2600000
    ds[path]={'before':a,'after':b}
  except Exception as exc:
    raise RuntimeError(f'{path}: {exc}') from exc
if '--all' in sys.argv:
  assert len(ds)==34,len(ds)
  for name,item in ds.items():
    if '/companion-display/' not in name: continue
    ground=[v['after'] for p,v in ds.items() if p.split('/')[-1]==name.split('/')[-1] and '/companion-display/' not in p]
    assert len(ground)==1,name
    assert min(item['after']['texture'])>=1024,name
    assert item['after']['faces']>=2*ground[0]['faces'],name
print(json.dumps(ds,ensure_ascii=False,indent=2))
