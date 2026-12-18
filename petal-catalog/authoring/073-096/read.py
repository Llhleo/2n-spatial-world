from pathlib import Path
import xml.etree.ElementTree as E,subprocess as sp
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor
import numpy as np
def icon(n):
 r=E.parse(f'sources/{n}.svg').getroot(); data=[(c.tag.split('}')[-1],{k:v if k!='d' else len(v) for k,v in c.attrib.items()})for c in r[:-2]]
 for who in ['face','label']:
  a=E.fromstring(E.tostring(r));omit=list(a)[-2:] if who=='face' else list(a)[:-2]
  for el in omit:a.remove(el)
  e=f'sources/{n}-{who}'; E.ElementTree(a).write(e+'.svg')
  sp.run(['inkscape',e+'.svg','-w','768','-o',e+'.png'],capture_output=True,check=True)
 a=Image.open(f'sources/{n}-label.png').convert('RGBA');a= a.crop(a.getbbox()); im=Image.new('RGB',a.size,'#aaa');im.paste(a,mask=a.getchannel('A'));im.save(f'sources/{n}-ocr.png')
 name=sp.run(['tesseract',f'sources/{n}-ocr.png','stdout','--psm','7'],capture_output=True,text=True).stdout.strip()
 return n,name,data
rows=list(ThreadPoolExecutor(4).map(icon,range(73,97)))
out=Image.new('RGB',(6*160,4*180),'#aab4c1');d=ImageDraw.Draw(out)
for idx,(n,name,data) in enumerate(rows):
 x=idx%6*160;y=idx//6*180;a=Image.open(f'sources/{n}-face.png').convert('RGBA');a=a.crop(a.getbbox());a.thumbnail((132,138));out.paste(a,(x+(160-a.width)//2,y+(142-a.height)//2),a);d.text((x+5,y+146),f'{n} {name}',fill='#071529')
 print(n,name,data)
out.save('sources/sheet.jpg')
