from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys,math
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';ft=lambda s:ImageFont.truetype(font,s)
ids=list(map(int,sys.argv[1:])) or list(range(1,25))
sheet=Image.new('RGB',(915,45+142*len(ids)),'#171c24');d=ImageDraw.Draw(sheet)
for c,h in enumerate(['# / species','official','front • PBR','three-quarter','edge','reverse']):d.text((7+153*c,12),h,fill='#e5e5e6',font=ft(16))
for row,i in enumerate(ids):
 path=next(Path('models').glob(f'{i:03}-*.glb'),None);y=42+row*142
 if path:d.text((7,y+55),path.stem,fill='#dee4e9',font=ft(13))
 for c,g in enumerate(['ref','front','angle','edge','back']):
  p=Path(f'private/{i}-gate.png') if c==0 else Path(f'qa/{i}-{g}.png')
  if not p.is_file():continue
  a=Image.open(p).convert('RGBA')
  if not c:
   a=a.crop(a.getbbox());a.thumbnail((117,117));t=Image.new('RGBA',(134,134));t.paste(a,((134-a.width)//2,(134-a.height)//2));a=t
  else:a=a.resize((134,134),Image.Resampling.LANCZOS)
  x=(c+1)*153+8;tile=Image.new('RGB',a.size,'#566575');tile.paste(a,mask=a.getchannel('A'));sheet.paste(tile,(x,y))
sheet.save('qa/views-%02d-%02d.jpg'%(ids[0],ids[-1]),quality=93)
