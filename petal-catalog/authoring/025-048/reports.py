import json,hashlib
from pathlib import Path
from sculpt import ROOT,LEG,PIN,D,NAMES
EV=ROOT/'evidence';rows=[]
for i,n in enumerate(NAMES,25):
 path=ROOT/'models'/f'{i:03}-{n}.glb';a=EV/f'analysis-{i}.json';g=EV/f'gpu-{i}.json'
 if not (a.exists() and g.exists()):continue
 aa=json.loads(a.read_text());gg=json.loads(g.read_text());sha=hashlib.sha256(path.read_bytes()).hexdigest()
 if aa['sha256']!=sha or gg['sha256']!=sha:continue
 aa['webgl']=gg;macro=EV/f'macro-{i}.json'; mm=json.loads(macro.read_text()) if macro.exists() else None
 if mm and mm['sha256']==sha:aa['macro']=mm
 aa['model']='models/'+path.name;aa['sourceRevision']='unsuffixed official SVG; sha256 above'
 aa['modelProvenance']=('https://github.com/Llhleo/2n-spatial-world/blob/'+PIN+'/public/assets/'+LEG[i]+'.glb') if i in LEG else 'sources/sculpt.py';aa['description']=D.get(i,'Existing pinned 2n world model; geometry and image payload unchanged; independently re-audited.')
 if i==46:aa['variantNote']='Base/three-lobed. Additional official art _4, _5, _6–_9 not represented by this base model.'
 if i==34:aa['variantNote']='Partial opacity of official Jelly is deliberate; shaded runtime view depends on background.'
 if i==48:aa['variantNote']='True zero foreground for the reference and +Z projection. Open wind ribbons (no solid boundary), visible only at elevation, are a display convention, not official geometry.'
 aa['pass']=bool(aa['icon']['pass_'] and aa['geometry']['pass_'] and gg['pass']);rows.append(aa)
(ROOT/'report.json').write_text(json.dumps({'scope':[25,48],'count':len(rows),'passed':sum(r['pass'] for r in rows),'records':rows},indent=2))
print([(r['id'],r['pass']) for r in rows])
