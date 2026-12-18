from pathlib import Path
import json,struct,hashlib,sys
import numpy as np
from scipy.sparse import coo_matrix,csgraph
for p in sorted(Path('models').glob('*.glb')):
 b=p.read_bytes();jl=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+jl]);raw=b[28+jl:]
 def get(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];nd={'SCALAR':1,'VEC3':3,'VEC2':2}[a['type']];dt={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  return np.frombuffer(raw,dtype=dt,offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*nd).reshape(-1,nd)
 pr=j['meshes'][0]['primitives'][0];q=get(pr['attributes']['POSITION']);norm=get(pr['attributes']['NORMAL']);v,ix=np.unique(q,axis=0,return_inverse=True);f=ix[get(pr['indices']).reshape(-1,3)];used,remap=np.unique(f,return_inverse=True);v=v[used];f=remap.reshape(-1,3);tri=v[f].astype('f8');e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);ed,c=np.unique(np.sort(e,axis=1),axis=0,return_counts=True);A=coo_matrix((np.ones(len(ed)),(ed[:,0],ed[:,1])),shape=(len(v),len(v)));ncomp=csgraph.connected_components(A,directed=False,return_labels=False)
 rec={'triangles':len(f),'positions':len(q),'seamWeldedVertices':len(v),'components':int(ncomp),'openEdges':int((c==1).sum()),'nonmanifoldEdges':int((c>2).sum()),'positiveVolume':float(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6),'finite':bool(np.isfinite(q).all() and np.isfinite(norm).all()),'depthToFrontSpan':float(np.ptp(q,axis=0)[2]/np.ptp(q,axis=0)[:2].max()),'sha256':hashlib.sha256(b).hexdigest()}
 Path('qa/'+p.stem+'-topology.json').write_text(json.dumps(rec,indent=2));print(p.stem,rec,flush=True)
