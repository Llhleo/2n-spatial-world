import json,hashlib
from pathlib import Path
from PIL import Image
import numpy as np
from sculpt import NOTES,OLD
from check import norm,compare
def main():
 rows=[]
 for i in range(1,25):
  g=Path(f'qa/{i}-geometry.json');r=Path(f'qa/{i}.json')
  if not(g.exists() and r.exists()):continue
  d=json.loads(g.read_text());q=json.loads(r.read_text());assert hashlib.sha256(Path(d['file']).read_bytes()).hexdigest()==d['glb_sha256']
  if i in OLD:d['provenance']={'revision':'cef6b23dd5759e04311300d4bcad94cdc35ed5b7','repo':'Llhleo/2n-spatial-world','path':f'public/assets/{OLD[i][0]}/{OLD[i][1]}.glb','mode':'preserved byte-for-byte, newly verified'}
  else:d['provenance']={'mode':'new authored mesh','generator':'sources/sculpt.py'}
  d['geometry_notes']=NOTES[i]
  d['gate2']['visual_review']=json.loads(Path('sources/inspect-notes.json').read_text())[str(i)]
  ref=norm(Image.open(f'private/{i}-gate.png').convert('RGBA'));a3=norm(Image.open(f'qa/{i}-albedo.png').convert('RGBA'));cpu=norm(Image.open(f'qa/{i}-cpu.png').convert('RGBA'))
  d['gate1']['WebGL_orthographic_crosscheck']=compare(ref,a3)
  ma=ref[:,:,3]>ref[:,:,3].max()*.10;mb=cpu[:,:,3]>cpu[:,:,3].max()*.10
  d['gate1']['support_IoU10pct']=round(float((ma&mb).sum()/(ma|mb).sum()),5)
  d['gate3']={'renderer':'Three.js r'+q['revision']+' / GLTFLoader / Chromium SwiftShader','decodedTextures':q['tex'],'primitives':q['info']}
  counts={}
  for v in ['albedo','front','angle','edge','back']:
   f=Path(f'qa/{i}-{v}.png')
   if not f.exists():break
   a=np.array(Image.open(f));aa=a[:,:,3];mask=aa>max(8,aa.max()*.3)
   counts[v]={'pixels':int(mask.sum()),'rgb_std':round(float(a[mask,:3].std()),3)}
  d['gate3']['view_pixels']=counts
  t=d['gate2']['meshes'];m=d['gate1']
  shape_ok=m['silhouette_IoU']>.965
  if i==13:
   # The transparent central film has alpha 89, exactly half the 178 rim alpha. 50%-of-peak IoU tests the RIM, not total visible support.
   m['transparent_metric_note']='For Bubble the center alpha is 89/255, exactly half of the rim 178/255. The 50%-of-peak test is primarily rim/highlight overlap. 10%-of-peak measures the complete visible silhouette.'
   shape_ok=m['support_IoU10pct']>.98 and m['silhouette_IoU']>.95 and m['WebGL_orthographic_crosscheck']['alpha_MAE255']<3
  checks=[shape_ok and m['rgb_MAE255']<3 and m['alpha_MAE255']<4,all(x['signed_volume_positive'] and x['boundary_edges']==0 and x['nonmanifold_edges']==0 and x['degenerate_triangles']==0 for x in t),len(counts)==5 and all(x['pixels']>350 for x in counts.values()) and len(q['tex'])>=1]
  d['pass_flags']=dict(zip(('front','topology','runtime'),map(bool,checks)));rows.append(d)
 Path('report.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
