import bpy, json, struct
from mathutils.bvhtree import BVHTree
from pathlib import Path
import numpy as np
report={}
import sys
base,out=map(Path,sys.argv[sys.argv.index('--')+1:])
for state,root in [('before',base),('after',out)]:
 for path in sorted((root/'public/assets').glob('*/sand.glb')):
  if path.parent.name=='map-flowers':continue
  b=path.read_bytes();l=struct.unpack_from('I',b,12)[0];j=json.loads(b[20:20+l]);buf=b[l+28:];prim=j['meshes'][0]['primitives'][0]
  def arr(i):
   a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];return np.frombuffer(buf,{5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*(3 if a['type']=='VEC3' else 1),offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
  p=arr(prim['attributes']['POSITION']);f=arr(prim['indices'])
  p=p/np.ptp(p,0).max(); quant=np.rint(p.astype('f8')*1.e8).astype('i8');_,ix,ids=np.unique(quant,axis=0,return_index=True,return_inverse=True);p=p[ix];f=ids[f]; used,fi=np.unique(f,return_inverse=True);p=p[used];f=fi.reshape(f.shape); parents=list(range(len(p)))
  def find(i):
   while parents[i]!=i:
    parents[i]=parents[parents[i]];i=parents[i]
   return i
  for a,b,c in f:
   root=find(a);parents[find(b)]=root;parents[find(c)]=root
  faceids=np.array([find(a) for a in f[:,0]]); edge=f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2); ue,count=np.unique(np.sort(edge,1),axis=0,return_counts=True);
  tree=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True,epsilon=0.0)
  pairs=np.array(tree.overlap(tree),dtype=int).reshape(-1,2);pairs=pairs[pairs[:,0]<pairs[:,1]];pairs=pairs[~np.any(f[pairs[:,0],:,None]==f[pairs[:,1],None,:],axis=(1,2))]
  k=path.parent.name+'-'+state
  same=(faceids[pairs[:,0]]==faceids[pairs[:,1]]) if len(pairs) else [];report[k]={'openAfter1e8Weld':int((count==1).sum()),'nonmanifoldAfter1e8Weld':int((count>2).sum()),'components':len(np.unique(faceids)),'withinBodyPairs':int(sum(same)),'betweenBodyPairs':int(len(pairs)-sum(same)),'samples':pairs[:5].tolist()}
  print(k, len(pairs),flush=True)
(out/'qa'/'blender-bvh.json').write_text(json.dumps(report,indent=2))
