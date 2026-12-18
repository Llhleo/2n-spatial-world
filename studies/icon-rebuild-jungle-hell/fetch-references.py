"""Prepare only explicitly requested, pinned official SVGs; reject changed bytes."""
from pathlib import Path
from urllib.request import urlopen
import json,hashlib
root=Path(__file__).resolve().parent
for name,ref in json.loads((root/'references.json').read_text()).items():
 b=urlopen(ref['url'],timeout=30).read(512_000)
 if hashlib.sha256(b).hexdigest()!=ref['sha256']:
  raise SystemExit(f'{name}: official bytes changed; review before updating the pin')
 dest=root/'source'/f'{name}.svg';dest.parent.mkdir(exist_ok=True);dest.write_bytes(b)
 print(name,ref['sha256'])
