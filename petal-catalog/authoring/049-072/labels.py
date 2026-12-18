from svgraster import raster
from pathlib import Path
from xml.etree import ElementTree as E
from PIL import Image,ImageDraw
import numpy as np
sh=Image.new('RGB',(900,4*100),'white');dr=ImageDraw.Draw(sh)
for i in range(49,73):
 root=E.parse('private/%s.svg'%i).getroot()
 for el in list(root)[:-2]:root.remove(el)
 a=raster(E.tostring(root),680);a=a.crop(a.getbbox());a=a.resize((136,max(14,round(a.height*136/a.width))),Image.Resampling.LANCZOS);x=(i-49)%6*150;y=(i-49)//6*100;sh.paste(a,(x,y+22),a);dr.text((x,y+4),str(i),fill='black')
sh.save('qa/label-sheet.png')
