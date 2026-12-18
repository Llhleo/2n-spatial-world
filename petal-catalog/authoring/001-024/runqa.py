from pathlib import Path
import base64,json,sys,time
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import os
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),H);Thread(target=srv.serve_forever,daemon=True).start();args=sys.argv[1:]
with sync_playwright() as pp:
 b=pp.chromium.launch(executable_path=os.getenv('CHROME','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--renderer-process-limit=2']);p=b.new_page();p.on('pageerror',lambda e:print(e,flush=True));p.goto('http://127.0.0.1:%d/sources/runtime.html'%srv.server_port);p.wait_for_function('window.ready')
 for i in list(map(int,args)) if args else list(range(1,25)):
  start=time.time();path=None
  while time.time()-start<90 and not path:
   path=next(Path('models').glob(f'{i:03}-*.glb'),None)
   if not path:time.sleep(1)
  if not path:print('absent',i,flush=True);continue
  try:
   out=p.evaluate('(f)=>window.one(f)',path.name)
   for k,v in out.pop('frames').items():Path(f'qa/{i}-{k}.png').write_bytes(base64.b64decode(v))
   Path(f'qa/{i}.json').write_text(json.dumps(out)); print(i,'Three',out['revision'],out['tex'], flush=True)
  except Exception as e:print(i,e,flush=True)
 b.close()
