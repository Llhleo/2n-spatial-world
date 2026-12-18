"""Generate manifest once the model, source and all three measured checks exist."""
from pathlib import Path
import json,re,sys,hashlib,ast
from PIL import Image,ImageDraw,ImageFont
cat=ast.parse(Path('sources/atelier.py').read_text());designs=ast.literal_eval(next(n.value for n in cat.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='designs'))
full=['Basil','Orange','Ant Egg','Poo','Relic','Lotus','Light Bulb','Cotton','Carrot','Bone','Plank','Tomato','Dark Mark','Rubber','Blood Stinger','Bur','Root','Ankh','Dice','Talisman of Evasion','Battery','Amulet','Compass','Disc']
short=['Basil','Orange','Egg','Poo','Relic','Lotus','Bulb','Cotton','Carrot','Bone','Plank','Tomato','Mark','Rubber','Stinger','Bur','Root','Ankh','Dice','Talisman','Battery','Amulet','Compass','Disc']
dig=json.loads(Path('qa/digests.json').read_text());out=[]
for f in sorted(Path('models').glob('*.glb')):
 p=Path('qa/'+f.stem+'.json');q=Path('qa/'+f.stem+'-topology.json')
 if not p.exists() or not q.exists():continue
 j=json.loads(p.read_text());t=json.loads(q.read_text());n=int(f.stem[:3]);s='71_6' if n==71 else str(n)
 actual_sha=hashlib.sha256(f.read_bytes()).hexdigest()
 if t['sha256']!=actual_sha or j.get('sha256',actual_sha)!=actual_sha:continue
 front=j['frontIoU']>=.965 and j['frontRGB_MAE_255']<=8
 topo= t['finite'] and t['openEdges']==0 and t['nonmanifoldEdges']==0 and t['positiveVolume']>0 and t['depthToFrontSpan']>.055
 runtime=j['webgl2'] and all(x['error']==0 and x['triangles']==t['triangles'] and x['pixels']>1000 for x in j['views'].values())
 status='approved legacy exception; deliberately unchanged' if n==60 else ('verified' if front and topo and runtime else 'review')
 out.append(dict(id=n,shortLabel=short[n-49],fullName=full[n-49],file=str(f),status=status,sha256=actual_sha,source='https://florr.io/petals/'+s+'.svg',source_sha256=dig[s],front=[0,0,-1 if n==71 else 1],up=[0,1,0],selectedVariant='functional Ultra, red/white needle on blue dial; base art has a grey inactive pointer' if n==71 else 'unsuffixed official artwork; no claim of all rarity renderings',shape=designs.get(n,'Approved original repaired tomato with intact flesh, calyx and UVs.' if n==60 else 'Approved two-sided compass: continuous turned case, raised dial, faceted needles and pivot on both faces.'),gate1={'pass':front,'frontIoU':j['frontIoU'],'rgbMAE255':j['frontRGB_MAE_255']},gate2=dict(passed=topo,**t),gate3=dict(passed=runtime,WebGL2=j['webgl2'],cameraCoverage=j['views'])))
Path('manifest.json').write_text(json.dumps(out,indent=2))
if out:
 ss=Image.new('RGB',(960,((len(out)+2)//3)*134+42),'#1c2029');draw=ImageDraw.Draw(ss);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15);draw.text((12,9),'CATALOGUE / 049—072     OFFICIAL     MODEL FRONT     OBLIQUE     BACK',font=font,fill='#d2dae2')
 for k,r in enumerate(out):
  stem=Path(r['file']).stem;x=k%3*320;y=k//3*134+42;draw.text((x+8,y+4),str(r['id'])+'   '+r['fullName'],font=font,fill='white')
  files=[Path('private/'+('71_6' if r['id']==71 else str(r['id']))+'.png')]+[Path('qa/'+stem+'-'+v+'.png') for v in ('front','oblique','back')]
  for idx,path in enumerate(files):
   im=Image.open(path).convert('RGBA');im=im.crop(im.getbbox());im.thumbnail((68,78),Image.Resampling.LANCZOS);xx=x+idx*78+5+(68-im.width)//2;yy=y+29+(78-im.height)//2;ss.paste(im,(xx,yy),im)
 ss.save('qa/turnaround.jpg',quality=93)
print([(r['id'],r['status']) for r in out])
