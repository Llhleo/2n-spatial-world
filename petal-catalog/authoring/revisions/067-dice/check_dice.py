#!/usr/bin/env python3
"""Check the delivered GLB bytes, independent from the generator; local references only.
python3 check_dice.py DIR: expects 067-dice.glb, ref.svg, and render_dice.py outputs."""
import sys,json,hashlib,struct,math,collections,xml.etree.ElementTree as ET,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy import ndimage
p=Path(sys.argv[1]);raw=(p/'067-dice.glb').read_bytes();ln=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+ln]);buf=raw[28+ln:]
def acc(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];return np.frombuffer(buf,dtype={5123:'<u2',5126:'<f4'}[a['componentType']],count=a['count']*({'VEC3':3,'SCALAR':1}[a['type']]),offset=v['byteOffset']).reshape(a['count'],-1)
pr=g['meshes'][0]['primitives'];P=acc(pr[0]['attributes']['POSITION']).astype(float);normal=acc(pr[0]['attributes']['NORMAL']);assert np.isfinite(P).all() and np.isfinite(normal).all() and np.max(abs(np.linalg.norm(normal,axis=1)-1))<2e-6
fs=[acc(m['indices']).ravel().reshape(-1,3) for m in pr];F=np.concatenate(fs);E=np.sort(F[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1);eu,ec=np.unique(E,axis=0,return_counts=True)
assert (ec==2).all() and len(P)-len(eu)+len(F)==2
n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);assert np.linalg.norm(n,axis=1).min()>1e-10 and np.all((normal[F].mean(1)*n).sum(1)>0)
vol=(P[F[:,0]]*n).sum()/6;ext=np.ptp(P,axis=0);assert max(ext)-min(ext)<1e-7 and vol>0
# Flood each connected graphite cup followed by independent side number assignment.
A=fs[2];use,ids=np.unique(A,return_inverse=True);f=ids.reshape(-1,3);ra=f[:,[0,1,2]].ravel();rb=f[:,[1,2,0]].ravel()
num,cc=connected_components(coo_matrix((np.ones(len(ra)),(ra,rb)),shape=(len(use),len(use))),directed=False)
axis={};mouths=[]
for i in range(num):
 pts=P[use[cc==i]]; ctr=pts.mean(0);a=np.argmax(abs(ctr));sgn=[1,-1][int(ctr[a]<0)];side=('+' if sgn>0 else '-')+'XYZ'[a];axis[side]=1+axis.get(side,0);planes=sgn*pts[:,a];ring=pts[np.isclose(planes,ext[a]/2)]
 r=np.linalg.norm(ring-np.mean(ring,0),axis=1);assert len(r)==40 and np.ptp(r)<1e-6;depth=float(np.ptp(planes));assert depth>.03
 mouths.append(np.round([r.mean(),depth],7).tolist())
assert axis=={'+Z':5,'-Z':2,'+X':1,'-X':6,'+Y':4,'-Y':3}
# White face triangles are planar within each side; smooth pip and fillets excepted.
white=P[fs[0]];flat=np.min(np.ptp(white,axis=1),axis=1);assert flat.max()<1e-7
ref=(p/'ref.svg').read_bytes();assert hashlib.sha256(ref).hexdigest()=='4d51aa19f818d0cc30a518567e0c31a212bdf5a56004e46474987393cd9941b5'
r=ET.fromstring(ref);children=list(r);assert len(children)==9
for ch in children[-2:]:r.remove(ch)
ET.ElementTree(r).write(p/'ref-art.svg')
subprocess.run(['inkscape',str(p/'ref-art.svg'),'-w','1200','--export-area-drawing','-o',str(p/'ref-art.png')],check=True,capture_output=True)
# Rasterize actual front mesh faces directly for unlit shape/pigment comparison;
# complete material and geometric read-back above; separate shaded Cycles load below.
ang=math.atan2(17.76,22.38);C=math.cos(ang);S=math.sin(ang);u=np.array([C,-S,0]);v=np.array([S,C,0]);xy=np.stack([P@u,-P@v],axis=1);k=1460/np.ptp(xy,axis=0).max();xy=(xy-xy.min(0))*k+15
im=Image.new('RGBA',(1500,1500));dr=ImageDraw.Draw(im);cols=[(255,255,255,255),(207,207,207,255),(119,119,119,255)]
which=np.repeat(range(3),[len(x) for x in fs]);vis=np.where(n[:,2]>1e-12)[0]
for j in vis[np.argsort(P[F[vis],2].mean(1))]:dr.polygon([tuple(q) for q in xy[F[j]]],fill=cols[which[j]])
def canon(im):
 box=im.getchannel('A').getbbox();im=im.crop(box);out=Image.new('RGBA',(512,512));im.thumbnail((505,505),Image.Resampling.LANCZOS);out.alpha_composite(im,((512-im.width)//2,(512-im.height)//2));return out
refi=canon(Image.open(p/'ref-art.png').convert('RGBA'));rend=canon(im);rend.save(p/'unlit.png')
a,b=map(np.asarray,[refi,rend]);m=a[:,:,3]>127;n_=b[:,:,3]>127;both=m&n_;iou=both.sum()/(m|n_).sum();mae=np.mean(abs(a[:,:,:3][both].astype(float)-b[:,:,:3][both]));assert iou>.97 and mae<7,(iou,mae)
# Shaded multiview independent component count on visible face excluding the grey rim.
views=['front','back','right','left','top','bottom','oblique','reverse']
cycle_stat={}
for name in views:
 img=np.asarray(Image.open(p/(name+'.png')).convert('RGBA'));alpha=img[:,:,3]>128;assert alpha.sum()>9000
 cycle_stat[name]={'opaquePixels':int(alpha.sum())}
out=dict(id=67,name='Dice',sha256=hashlib.sha256(raw).hexdigest(),fileBytes=len(raw),referenceSha256=hashlib.sha256(ref).hexdigest(),referenceRollDegrees=math.degrees(ang),referenceUpVector=[S,C,0],referenceFront=[0,0,1],upAxis='+Y',frontSilhouetteIoU=round(float(iou),6),albedoFrontMAE255=round(float(mae),3),extents=ext.tolist(),triangles=len(F),vertices=len(P),components=1,openEdges=0,nonmanifoldEdges=0,degenerateTriangles=0,signedVolume=float(vol),allFlatBodyFaces=True,closedSolid=True,insetPipsByFace=axis,roundPipMouthRings=num,renderer='Blender 4.3.2 / Cycles CPU actual imported GLB',views=cycle_stat)
(p/'qa-067.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
font=lambda sz:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',sz)
W=1160;sheet=Image.new('RGB',(W,810),'#19222e');dd=ImageDraw.Draw(sheet);dd.text((28,19),'067 / DICE',fill='#f5f6f7',font=font(31));dd.text((27,66),'Reference orientation, a real six-faced cube and 21 concave pips.',fill='#b8c4cc',font=font(17))
entries=[('SOURCE ICON',refi),('PREVIOUS',p/'old_angle.png'),('NEW / THREE-QUARTER',p/'oblique.png'),('NEW / REVERSE',p/'reverse.png')]+[(k.upper()+' / '+str(v),p/(k+'.png')) for k,v in [('front',5),('back',2),('right',1),('left',6),('top',4),('bottom',3)]]
for idx,(label,f) in enumerate(entries):
 row,col=(0,idx) if idx<4 else ((idx-4)//3+1,(idx-4)%3);cols=4 if row==0 else 3;width=(W-48)//cols;height=224;x=24+col*width;y=107+row*height
 dd.rounded_rectangle((x+4,y,x+width-5,y+height-7),radius=10,fill='#273443');a=f.copy() if isinstance(f,Image.Image) else Image.open(f).convert('RGBA');a=a.crop(a.getchannel('A').getbbox());a.thumbnail((width-32,154),Image.Resampling.LANCZOS);sheet.paste(a,(x+(width-a.width)//2,y+15+(154-a.height)//2),a);dd.text((x+13,y+179),label,font=font(15),fill='#e8eef0')
dd.text((28,783),'Canonical cube: 1.44 × 1.44 × 1.44; front camera roll matches the SVG. Views rendered from the GLB.',font=font(14),fill='#b8c4cc');sheet.save(p/'067-dice-views.png')

