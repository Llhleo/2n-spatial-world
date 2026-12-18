from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
import hashlib,sys,json,base64,mimetypes,os
from PIL import Image
import numpy as np
here=Path.cwd();three=Path(os.environ.get('THREE','/tmp/petal-recheck-root/repo/node_modules/three'))
payload={}
def route(r):
 p=urlsplit(r.request.url).path
 if p=='/':r.fulfill(body='<script type=importmap>{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script><script src="/sources/render.js" type=module></script>',content_type='text/html');return
 root=three if p.startswith('/three/') else here
 f=root/(p[7:] if p.startswith('/three/') else p[1:])
 if not f.exists():r.abort();return
 r.fulfill(body=payload[p] if p in payload else f.read_bytes(),content_type=mimetypes.guess_type(f.name)[0] or 'application/octet-stream')
def norm(a):
 mask=np.array(a)[...,3];yy,xx=np.where(mask>.5*mask.max());a=a.crop((xx.min(),yy.min(),xx.max()+1,yy.max()+1));sc=288/max(a.size);a=a.resize((max(1,round(a.width*sc)),max(1,round(a.height*sc))),Image.Resampling.LANCZOS);o=Image.new('RGBA',(304,304));o.paste(a,((o.width-a.width)//2,(o.height-a.height)//2));return np.array(o).astype(float)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME','/tmp/petal-recheck-textures/chrome-headless-shell-linux64/chrome-headless-shell'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage']);pg=b.new_page();pg.route('http://qa.test/**',route);pg.goto('http://qa.test');pg.wait_for_function('typeof window.cap==="function"')
 for f in sorted(Path('models').glob('*.glb')):
  n=int(f.stem[:3])
  if sys.argv[1:] and str(n) not in sys.argv[1:]:continue
  payload['/'+str(f)]=f.read_bytes()
  rs=pg.evaluate('([file,sign])=>window.cap(file,sign)', ['/'+str(f), -1 if n==71 else 1]);frames=rs.pop('images');rs['sha256']=hashlib.sha256(payload['/'+str(f)]).hexdigest()
  for k,v in frames.items():Path('qa/'+f.stem+'-'+k+'.png').write_bytes(base64.b64decode(v.split(',')[1]))
  ref=norm(Image.open('private/'+('71_6' if n==71 else str(n))+'.png').convert('RGBA'));rend=norm(Image.open('qa/'+f.stem+'-front.png').convert('RGBA'));ma=ref[...,3]>127;mb=rend[...,3]>127;al=ma&mb;rs['frontIoU']=round(float(al.sum()/(ma|mb).sum()),5);rs['frontRGB_MAE_255']=round(float(np.abs(ref[al,:3]-rend[al,:3]).mean()),3)
  Path('qa/'+f.stem+'.json').write_text(json.dumps(rs,indent=2));print(n,rs,flush=True)
