"""Run from the kit root. Only fetch public official art; stop if any published SHA changes."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,hashlib,json
Path('sources').mkdir(exist_ok=True);Path('models').mkdir(exist_ok=True);Path('evidence').mkdir(exist_ok=True);Path('cache').mkdir(exist_ok=True)
def get(item):
 url,sha=item;n=url.split('/')[-1];dest=Path('sources')/n if n.endswith('.svg') else Path('cache/pinned97.glb')
 if not dest.exists():subprocess.run(['curl','-fLsS','--retry','2',url,'-o',str(dest)],check=True)
 if hashlib.sha256(dest.read_bytes()).hexdigest()!=sha:raise ValueError(f'Source changed: {url}')
pins=json.load(open('editable/pins.json'));list(ThreadPoolExecutor(5).map(get,pins.items()))
