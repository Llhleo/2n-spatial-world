"""Verify final GLB topology/accessors/transparent negative space / tier sizes.
Usage: python audit.py REBUILT_CHECKOUT (no network, no renderer required)."""
from pathlib import Path
import io,sys,json
import numpy as np
from PIL import Image
def check(f):
 b=f.read_bytes();l=int.from_bytes(b[12:16],'little');j=json.loads(b[20:20+l]);assert b[:4]==b'glTF' and len(b)==int.from_bytes(b[8:12],'little')
 assert len(j['nodes'])==len(j['meshes'])==len(j['meshes'][0]['primitives'])==1
 assert j['nodes'][0]=={'mesh':0} and not j.get('extensionsRequired')
 p=j['meshes'][0]['primitives'][0];a=p['attributes'];assert {'POSITION','NORMAL','TEXCOORD_0'}<=a.keys()
 assert p.get('mode',4)==4 and j['materials'][0].get('alphaMode','OPAQUE')=='OPAQUE'
 def view(i):
  v=j['bufferViews'][i];o=28+l+v.get('byteOffset',0);return b[o:o+v['byteLength']]
 def arr(i):
  v=j['accessors'][i];dt={5123:'<u2',5126:'<f4',5125:'<u4'}[v['componentType']];return np.frombuffer(view(v['bufferView']),dt,offset=v.get('byteOffset',0)).reshape(v['count'],-1)
 pos=arr(a['POSITION']);n=arr(a['NORMAL']);uv=arr(a['TEXCOORD_0']);tri=arr(p['indices']).reshape(-1,3)
 assert tri.max()<len(pos) and np.all(np.isfinite(pos)) and np.isfinite(uv).all() and np.max(np.abs(np.linalg.norm(n,axis=1)-1))<1e-5
 assert np.ptp(pos,axis=0).min()>np.ptp(pos,axis=0).max()*.04
 albedo=j['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture'];img=Image.open(io.BytesIO(view(j['images'][j['textures'][albedo['index']]['source']]['bufferView'])));assert img.mode=='RGB'
 assert img.size==((1024,1024) if f.parent.name=='companion-display' else (512,512))
 # Ignore only genuine UV/normal seams. Check exact published float32 positions,
 # not tolerant proximity: cracks or folded triangles must not be hidden by welding.
 xyz,iv=np.unique(pos,axis=0,return_inverse=True);g=iv[tri]
 edge=np.concatenate([g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]);_,c=np.unique(np.sort(edge,axis=1),axis=0,return_counts=True);assert (c==2).all(),(f,int((c==1).sum()),int((c>2).sum()))
 assert (np.linalg.norm(np.cross(pos[tri[:,1]]-pos[tri[:,0]],pos[tri[:,2]]-pos[tri[:,0]]),axis=1)>0).all()
 return len(tri)
if __name__=='__main__':
 p=Path(sys.argv[1])/'public/assets';r={}
 for name in ['bur','compass','peas','tomato','corruption','darkmark']:
  k='hell' if name in ['darkmark','corruption'] else 'jungle';base=check(p/(k+'-petals')/(name+'.glb'))
  if name!='bur': assert check(p/'companion-display'/(name+'.glb'))>=2*base
  print(name,'OK')
