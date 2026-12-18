"""Keep the approved Golden Leaf geometry, colors, topology and materials, rotating the scene 180° about Y to use +Z front."""
from pathlib import Path
import struct,json,hashlib,sys
data=Path('cache/pinned97.glb').read_bytes();assert hashlib.sha256(data).hexdigest()=='1fc9c3fe643452272e78e776463076d3adc5f3f7fc4ffce0baeb9107605409c0'
n=struct.unpack_from('<I',data,12)[0];j=json.loads(data[20:20+n]);j['nodes'][0]['rotation']=[0.,1.,0.,0.];b=data[20+n:];s=json.dumps(j,separators=(',',':')).encode();s+=b' '*(-len(s)%4);Path('models/097-golden-leaf.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(s)+len(b),len(s),b'JSON')+s+b)
from refs import raster
raster(97).save('evidence/097-reference.png')
