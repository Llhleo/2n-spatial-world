"""Cancel opposed coincident sheets created at piece tangencies by VTK decimation."""
from pathlib import Path
import json,struct,numpy as np,sys
def clean(path):
 b=path.read_bytes();l=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+l]);raw=bytearray(b[28+l:]);p=j['meshes'][0]['primitives'][0];va=j['accessors'][p['attributes']['POSITION']];a=j['accessors'][p['indices']];v=j['bufferViews'][a['bufferView']];off=v['byteOffset'];dt={5123:'<u2',5125:'<u4'}[a['componentType']];f=np.frombuffer(raw,dt,offset=off,count=a['count']).reshape(-1,3).copy();q=np.frombuffer(raw,'<f4',offset=j['bufferViews'][va['bufferView']]['byteOffset'],count=va['count']*3).reshape(-1,3);_,ix=np.unique(q,axis=0,return_inverse=True);w=ix[f];_,first,inv,count=np.unique(np.sort(w,axis=1),axis=0,return_index=True,return_inverse=True,return_counts=True);wrong=(count[inv]>1)
 if not wrong.any():return
 # Opposite winding duplicates form zerovolume flaps. A third copy would be ambiguous.
 assert not (count>2).any();tri=q[f];norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
 for k in np.nonzero(count==2)[0]:
  nn=norm[inv==k];assert np.dot(nn[0],nn[1])<0
 kept=f[~wrong].tobytes();raw[off:off+len(kept)]=kept;shape=f[~wrong].shape;a['count']=shape[0]*3;v['byteLength']=len(kept);js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4);data=struct.pack('<4sII',b'glTF',2,28+len(js)+len(raw))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(raw),b'BIN\0')+raw
 out=path.with_suffix('.candidate');out.write_bytes(data);out.replace(path)
 # Existing captures must be regenerated from changed bytes.
 for s in ('','-topology'):
  old=Path('qa/'+path.stem+s+'.json')
  if old.exists():old.unlink()
 print('clean:',path.stem,'cancelled',wrong.sum(),flush=True)
if __name__=='__main__':
 for f in Path('models').glob('*.glb'):
  if int(f.stem[:3]) not in (60,71):clean(f)
