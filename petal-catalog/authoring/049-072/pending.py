from pathlib import Path
import json,sys
bad=[]
for f in Path('models').glob('*.glb'):
 try:
  q=json.loads(Path('qa/'+f.stem+'.json').read_text());t=json.loads(Path('qa/'+f.stem+'-topology.json').read_text());needs=q['views']['front']['triangles']!=t['triangles']
 except: needs=True
 if needs:bad.append(str(int(f.stem[:3])))
print(' '.join(sorted(bad)))
