from pathlib import Path
import numpy as np,json,struct,io
from PIL import Image
from scipy.sparse import coo_matrix,csgraph
def load(path):
 b=Path(path).read_bytes();l=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+l]);data=bytearray(b[28+l:]);pr=j['meshes'][0]['primitives'][0]
 def view(i):
  v=j['bufferViews'][i];s=v.get('byteOffset',0);return memoryview(data)[s:s+v['byteLength']]
 def arr(a):
  a=j['accessors'][a];return np.frombuffer(view(a['bufferView']),{5123:'<u2',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 p,n,u=[arr(pr['attributes'][k]) for k in ['POSITION','NORMAL','TEXCOORD_0']];f=arr(pr['indices']).reshape(-1,3);im=np.array(Image.open(io.BytesIO(view(j['images'][0]['bufferView']))).convert('RGB'))
 return b[:l+28],data,p,n,u,f,im
def graph(p,F):
 P,ii,inv=np.unique(p,axis=0,return_index=True,return_inverse=True);P=P.astype('f8');f=inv[F];ee=f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2);_,ids=csgraph.connected_components(coo_matrix((np.ones(len(ee)),ee.T),shape=(len(P),len(P))),directed=False)
 return P,ii,inv,f,ids
