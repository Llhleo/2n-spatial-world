from pathlib import Path
from urllib.request import urlopen
from hashlib import sha256
from xml.etree import ElementTree as E
import json,subprocess,tempfile
for d in ['models','variants','evidence','private','sources']:Path(d).mkdir(exist_ok=True)
for path,(url,h) in json.loads((Path(__file__).parent/'pins.json').read_text()).items():
 f=Path(path)
 if not f.exists():f.write_bytes(urlopen(url).read())
 assert sha256(f.read_bytes()).hexdigest()==h,(url,'source no longer matches pinned edition')
 if f.suffix=='.svg':
  r=E.parse(f).getroot();assert r[-1].get('fill')=='#fff' and r[-2].get('stroke')=='#000'
  for layer in list(r)[-2:]:r.remove(layer)
  with tempfile.NamedTemporaryFile('wb',suffix='.svg') as tmp:
   tmp.write(E.tostring(r));tmp.flush();subprocess.run(['inkscape',tmp.name,'-w','768','-o',str(f.with_name(f.stem+'-face.png'))],check=True)
