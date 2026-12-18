from pathlib import Path
from PIL import Image,ImageDraw
import sys
items=sorted(Path('evidence').glob('*/contact.jpg'))
if len(sys.argv)>1:items=[p for p in items if int(p.parent.name[:3]) in set(map(int,sys.argv[1:]))]
if not items:quit()
o=Image.new('RGB',(1040,156*len(items)),'#1e292f');dr=ImageDraw.Draw(o)
for i,p in enumerate(items):
 im=Image.open(p);im.thumbnail((978,152));o.paste(im,(62,i*156));dr.text((6,65+i*156),p.parent.name,fill='white')
o.save('private/review.jpg',quality=91)
