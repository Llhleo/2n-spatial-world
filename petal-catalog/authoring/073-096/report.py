from pathlib import Path
import json,hashlib
from PIL import Image
rows=[];vrows=[]
for f in sorted([*Path('models').glob('*.glb'),*Path('variants').glob('*.glb')]):
 d=Path('evidence')/(f.stem[:3] if 'unique' not in f.name else '094-unique')
 if not (d/'gates.json').exists():continue
 g=json.loads((d/'gates.json').read_text());sha=hashlib.sha256(f.read_bytes()).hexdigest()
 if sha!=g['modelSha256']: continue
 spec=g['species'];stats=g['G1_independent_inkscape_vs_native_unlit'];meshes=g['G2_geometry_multiview'];runtime=g['G3_native_GLTFLoader'];assert stats['iou']>.965 and stats['overlapRGBmae255']<5 and stats['overlapAlphaMAE255']<5,(f,stats)
 assert all(not any(m[c] for c in ['weldedBoundaryEdges','nonManifoldEdges','orientationDefects','degenerateFaces']) for m in meshes),(f,meshes)
 assert runtime['webgl'] and all(m['uv'] and m['space']=='srgb' and m['width']>0 for m in runtime['maps'])
 ds={}
 for x in ['lit','quarter','side','back','rear']:
  im=Image.open(d/(x+'.png'));b=im.getchannel('A').getbbox();assert b and min(b[2]-b[0],b[3]-b[1])>8;ds[x]=b
 entry={'asset':f.name,'source':spec['source'],'official_url':spec['source'],'source_sha256':spec['source_sha256'],'official_sha256':spec['source_sha256'],'model_sha256':sha,'creatorSpec':spec['creator_spec'],'front':'+Z','up':'+Y','referenceObjectMaskIoU':stats['iou'],'frontRGBMeanAbsoluteError_255':stats['overlapRGBmae255'],'frontAlphaMAE255':stats['overlapAlphaMAE255'],'three':'180','solids':meshes,'renderViewBbox':ds,'evidence':str(d/'gates.json'),'credits':spec.get('mesh_credit'),'variant':'Unique' if 'unique' in f.name else 'Base'}
 (vrows if 'unique' in f.name else rows).append(entry)
Path('report.json').write_text(json.dumps(rows,indent=2));Path('variants/report.json').write_text(json.dumps(vrows,indent=2))
print(len(rows),len(vrows),flush=True)
