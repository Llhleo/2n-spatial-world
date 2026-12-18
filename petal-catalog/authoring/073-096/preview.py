from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';font=lambda size,b=False:ImageFont.truetype(B if b else F,size)
files=sorted(Path('models').glob('*.glb'));out=Image.new('RGB',(1352,1090),'#eff1ee');d=ImageDraw.Draw(out);d.text((28,15),'PETAL STUDIES  /  073—096',font=font(34,True),fill='#172d35');d.text((30,64),'24 base forms   ·   Textured / editable mesh   ·   Three.js studio renders, three-quarter view',font=font(17),fill='#40575c')
for i,f in enumerate(files):
 s=f.stem;n=int(s[:3]);box=i%6*220+24,i//6*244+102;x,y=box;d.rounded_rectangle((x,y,x+205,y+225),11,fill='#d4ddd6',outline='#c1ccc7',width=1);d.text((x+12,y+8),s[:3],font=font(13),fill='#62736a');im=Image.open(f'evidence/{n:03d}/quarter.png').convert('RGBA');im=im.crop(im.getbbox());im.thumbnail((171,146),Image.Resampling.LANCZOS);out.paste(im,(x+(205-im.width)//2,y+37+(146-im.height)//2),im);label=s[4:].replace('-',' ').title();d.text((x+12,y+192),label,font=font(14,True),fill='#18372b')
out.save('preview-073-096.jpg',quality=93)
