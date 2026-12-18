from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import urllib.request,hashlib,subprocess,json,xml.etree.ElementTree as E,io
from PIL import Image,ImageDraw
import numpy as np
p=Path('private');p.mkdir(exist_ok=True)
def run(n):
 try:
  data=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','20','https://florr.io/petals/'+n+'.svg'])
  r=E.fromstring(data)
  assert r.tag.endswith('svg')
 except Exception as e:return(n,str(e))
 (p/(n+'.svg')).write_bytes(data)
 tags=[v.tag.split('}')[-1] for v in r];els=list(r)
 assert els[-1].get('fill')=='#fff' and els[-2].get('stroke')=='#000',(n,tags)
 for el in els[-2:]:r.remove(el)
 f=p/(n+'-art.svg');E.ElementTree(r).write(f)
 subprocess.run(['inkscape',str(f),'-w',('2400' if n=='72' else '480'),'-o',str(p/(n+'.png'))],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 im=Image.open(p/(n+'.png')).convert('RGBA');im=im.crop(im.getbbox());im.save(p/(n+'.png'))
 return(n,hashlib.sha256(data).hexdigest())
if __name__=='__main__':
 ns=list(map(str,range(49,73)))+['71_6'];d=dict(ThreadPoolExecutor(6).map(run,ns));print(d);Path('qa/digests.json').write_text(json.dumps(d,indent=2)); sheet=Image.new('RGB',(900,((len(ns)+5)//6)*148),'#33383e');dr=ImageDraw.Draw(sheet)
 for i,n in enumerate(ns):
  f=p/(n+'.png')
  if f.exists():
   a=Image.open(f);a.thumbnail((116,112));x=(i%6)*150;y=(i//6)*148;sheet.paste(a,(x+12,y+19),a);dr.text((x+7,y+2),n,fill='white')
 sheet.save('qa/reference-sheet.jpg')
