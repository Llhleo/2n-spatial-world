import os,sys,json,threading,base64,hashlib
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]; EV=ROOT/'evidence'; EV.mkdir(exist_ok=True)
three=Path(os.environ.get('THREE_DIR',str(ROOT/'node_modules/three'))).resolve()
class H(SimpleHTTPRequestHandler):
 def log_message(self,*_):pass
 def translate_path(self,path):
  if path.startswith('/three/'):return str(three/path[len('/three/'):])
  return str(ROOT/path.split('?',1)[0].lstrip('/'))
s=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as pp:
 b=pp.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox']);p=b.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)));p.goto('http://127.0.0.1:%d/sources/gpu.html'%s.server_port);p.wait_for_function('window.ready',timeout=120000)
 for path in sorted((ROOT/'models').glob('*.glb')):
  i=int(path.stem[:3]);macro='--macro' in sys.argv;report=EV/(f'macro-{i}.json' if macro else f'gpu-{i}.json');sha=hashlib.sha256(path.read_bytes()).hexdigest()
  if report.exists() and json.loads(report.read_text())['sha256']==sha:continue
  fr=[0,1,0] if i==46 else ([0,0,-1] if i in (26,32,36) else [0,0,1]);up=[0,0,-1] if i==46 else [0,1,0];errs.clear()
  d=p.evaluate('([p,f,u,m])=>verify(p,f,u,m)',['/models/'+path.name,fr,up,macro])
  for k,v in d.pop('frames').items():(EV/(f'{i}-{k}.png')).write_bytes(base64.b64decode(v))
  d.update(errors=errs.copy(),sha256=sha);d['pass']=d['glError']==0 and not errs and all(t['uploaded'] and min(t['width'],t['height'])>0 for t in d['textures']) and (d['drawnPixels']['macro']>20 if macro else (all(d['drawnPixels'][v]>20 for v in ('oblique','back')) and (d['drawnPixels']['front']>20 if i!=48 else d['drawnPixels']['front']==0)));report.write_text(json.dumps(d,indent=2));print(i,d['pass'],flush=True)
 b.close()
