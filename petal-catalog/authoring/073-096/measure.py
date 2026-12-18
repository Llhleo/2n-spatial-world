"""Re-score native render against independent Inkscape render with identical threshold for both images.
Using different peak-relative thresholds can straddle Bubble's .349 fill, counting the entire interior missing."""
from qa import *
for p in sorted(Path('evidence').glob('*/gates.json')):
 g=json.loads(p.read_text());d=p.parent;n='94_9' if d.name=='094-unique' else int(d.name);s=metric(n,d);g['G1_independent_inkscape_vs_native_unlit']=s;p.write_text(json.dumps(g,indent=2));print(n,s['iou'],s['softAlphaIoU'])
