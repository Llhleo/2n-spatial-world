"""Package only deliverables, never a raw SVG/private cache."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from collections import Counter
from hashlib import sha256
import json,subprocess
subprocess.run(['python','authoring/report.py'],check=True)
assert len(json.loads(Path('report.json').read_text()))==24 and len(json.loads(Path('variants/report.json').read_text()))==1
subprocess.run(['python','authoring/preview.py'],check=True)
files=[*Path('models').glob('*.glb'),*Path('variants').glob('*.glb'),Path('report.json'),Path('variants/report.json'),Path('README.md'),Path('preview-073-096.jpg')]+[p for p in Path('evidence').rglob('*') if p.is_file()]+[p for p in Path('authoring').glob('*') if p.is_file() and p.suffix in ('.py','.html','.json') and p.name not in ('read.py','montage.py')]
name=Path('petals-073-096-source-and-proof.zip')
assert not any(f.suffix=='.svg' for f in files)
with ZipFile(name,'w',ZIP_DEFLATED,compresslevel=3) as z:
 for f in files:z.write(f,f.as_posix())
with ZipFile(name) as z:assert z.testzip() is None and len([p for p in z.namelist() if p.endswith('.glb')])==25
r=json.loads(Path('report.json').read_text());print('base',len(r),'iou',min(x['referenceObjectMaskIoU'] for x in r),max(x['referenceObjectMaskIoU'] for x in r),'maxRGB',max(x['frontRGBMeanAbsoluteError_255'] for x in r),'maxAlpha',max(x['frontAlphaMAE255'] for x in r),'sizeMB',name.stat().st_size/1024**2,'sha256',sha256(name.read_bytes()).hexdigest())
