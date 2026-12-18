"""Retrieve the exact official first-party inputs for a local reconstruction (not redistributed)."""
from pathlib import Path
from urllib.request import Request, urlopen
import os, json, hashlib
here=Path(__file__).resolve().parent
dst=Path(os.environ.get('FLORR_PETAL_REFERENCES',here/'.refs'))
dst.mkdir(parents=True,exist_ok=True)
for name,spec in json.loads((here/'references.json').read_text()).items():
 with urlopen(Request(spec['url'],headers={'User-Agent':'2n-petal-model-study/1.0'}),timeout=30) as response: data=response.read(1024*1024)
 if hashlib.sha256(data).hexdigest()!=spec['sha256']: raise RuntimeError(f'{name}: upstream bytes changed; not using this reference')
 (dst/(name+'.svg')).write_bytes(data)
 print(name,spec['sha256'])
