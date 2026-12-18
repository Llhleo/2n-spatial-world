from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[1];E=R/'evidence';V=['cpu','front','oblique','edge','back'];fnt=ImageFont.truetype('DejaVuSans.ttf',15)
for start in range(25,49,8):
 sh=Image.new('RGB',(100+5*145,24+8*135),'#151922');d=ImageDraw.Draw(sh)
 for j,k in enumerate(V):d.text((101+j*145,3),k,fill='white',font=fnt)
 for row,i in enumerate(range(start,start+8)):
  y=24+135*row;d.text((5,y+51),next((t.stem for t in (R/'models').glob(f'{i:03}*.glb')),str(i)),fill='white',font=fnt)
  for j,k in enumerate(V):
   p=E/f'{i}-{k}.png'
   if not p.exists():continue
   pic=Image.open(p).convert('RGBA');pic.thumbnail((138,133),Image.Resampling.LANCZOS);sh.paste(pic,(102+j*145,y),pic)
 sh.save(E/f'views-{start}.jpg',quality=87)
