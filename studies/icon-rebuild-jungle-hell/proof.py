"""Render pre/post GLBs with fixed cameras, framing, lighting, neutral background.
Usage: python3 proof.py ORIGINAL_CHECKOUT OUTPUT_CHECKOUT. Requires C++17.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
import numpy as np,ctypes as ct,sys,io,json,struct,subprocess,tempfile,xml.etree.ElementTree as E
from svgraster import raster
here=Path(__file__).resolve().parent;temp=tempfile.TemporaryDirectory();so=Path(temp.name)/'r.so';subprocess.run(['g++','-O2','-std=c++17','-shared','-fPIC',str(here/'shade.cpp'),'-o',str(so)],check=True);lib=ct.CDLL(str(so));I=ct.c_int;P=ct.c_void_p;lib.shade.argtypes=[I,I,P,P,P,I,I,P,P]
def load(f):
 b=f.read_bytes();l=int.from_bytes(b[12:16],'little');j=json.loads(b[20:20+l]);o=l+28
 def view(i):
  bv=j['bufferViews'][i];a=o+bv.get('byteOffset',0);return b[a:a+bv['byteLength']]
 def arr(i):
  k=j['accessors'][i];return np.frombuffer(view(k['bufferView']),{5123:'<u2',5125:'<u4',5126:'<f4'}[k['componentType']],offset=k.get('byteOffset',0)).reshape(k['count'],-1)
 p=j['meshes'][0]['primitives'][0];at=p['attributes'];tex=Image.open(io.BytesIO(view(j['images'][0]['bufferView']))).convert('RGB');return arr(at['POSITION']),arr(p['indices']).reshape(-1,3).astype('i4'),arr(at['NORMAL']),arr(at['TEXCOORD_0']),np.asarray(tex)
def render(obj,sgn,yaw,pitch,center,span,S=504):
 p,f,n,uv,tex=obj;p=p-center;yaw=np.radians(yaw);pitch=np.radians(pitch);eye=np.array([sgn*np.sin(yaw)*np.cos(pitch),np.sin(pitch),sgn*np.cos(yaw)*np.cos(pitch)]);right=np.cross([0,1,0],eye);right/=np.linalg.norm(right);up=np.cross(eye,right)
 v=np.ascontiguousarray(np.c_[S*.5+(p@right)*(S*.82/span),S*.5-(p@up)*(S*.82/span),p@eye,uv,n@right,n@up,n@eye],dtype='f4');m=np.zeros((S,S),'u1');im=np.zeros((S,S,3),'u1');im[:]=[40,46,55];lib.shade(S,len(f),f.ctypes.data,v.ctypes.data,tex.ctypes.data,tex.shape[1],tex.shape[0],im.ctypes.data,m.ctypes.data);return Image.fromarray(im),m>128
def original(name):
 e=E.parse(here/'source'/f'{name}.svg').getroot();e.remove(e[-1]);e.remove(e[-1]);a=raster(E.tostring(e),1210);return a.crop(a.getbbox())
def mask_iou(src,m):
 s=np.asarray(src)[:,:,3];s=s>.5*s.max();ty,tx=np.where(m);m=m[ty.min():ty.max()+1,tx.min():tx.max()+1];s=np.asarray(Image.fromarray(s).resize((m.shape[1],m.shape[0]),Image.Resampling.NEAREST));iou=(s&m).sum()/(s|m).sum()
 return round(float(iou),4), int(nd.label(np.pad(~m,1,constant_values=True))[1]-1)
def font(size,bold=False):
 try:return ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
 except:return ImageFont.load_default()
if __name__=='__main__':
 before,after=map(Path,sys.argv[1:3]);qa=[]
 for tier in ['ground','display']:
  names=['bur','peas','tomato','compass','darkmark','corruption'] if tier=='ground' else ['peas','tomato','compass','darkmark','corruption']
  S=180;left=145;W=left+5*S+30;H=100+len(names)*S+40
  sheet=Image.new('RGB',(W,H),(27,32,39));draw=ImageDraw.Draw(sheet);draw.text((22,13),f'Jungle / Hell    ·    {tier.upper()}',font=font(22,True),fill='#e7eaf0');draw.text((22,43),'Original item shapes and their volumetric reconstructions. Identical framing, lighting and pose within each pair.',font=font(13),fill='#aab4c3')
  for i,t in enumerate(['Official icon','Before / front','After / front','Before / 38°','After / 38°']):draw.text((left+S*i+10,72),t,font=font(13,True),fill='#c5d4c3' if i%2==0 else '#a4adbb')
  for idx,name in enumerate(names):
   kind='hell' if name in ['darkmark','corruption'] else 'jungle';sub='companion-display' if tier=='display' else kind+'-petals';f=Path('public/assets')/sub/f'{name}.glb';old=load(before/f);new=load(after/f);p=old[0];ctr=(p.max(0)+p.min(0))/2;span=np.ptp(p,axis=0).max();sgn=-1 if name in ['darkmark','corruption','compass'] else 1;y=100+idx*S
   icon=original(name);back=Image.new('RGB',(S,S),(89,99,110) if name=='corruption' else (40,46,55));sz=round(S*.82);icon2=icon.copy();icon2.thumbnail((sz,sz),Image.Resampling.LANCZOS);back.paste(icon2,((S-icon2.width)//2,(S-icon2.height)//2),icon2);sheet.paste(back,(left,y))
   draw.text((20,y+67),'Dark Mark' if name=='darkmark' else name.title(),font=font(16,True),fill='#f1f3f6');draw.text((20,y+91),kind.title(),font=font(12),fill='#abb9c6')
   for j,(obj,yaw,pitch) in enumerate([(old,0,0),(new,0,0),(old,38,16),(new,38,16)]):
    im,m=render(obj,sgn,yaw,pitch,ctr,span)
    if j==1:
     iou,holes=mask_iou(icon,m);qa.append({'name':name,'tier':tier,'front_contour_iou':iou,'rendered_through_holes':holes,'old_triangles':len(old[1]),'new_triangles':len(new[1])})
    sheet.paste(im.resize((S,S),Image.Resampling.LANCZOS),(left+(j+1)*S,y))
  draw.text((20,H-28),'Offline GLB rasterization, not an in-game or device capture. Source SVG lettering excluded; Corruption uses opaque graphite.',font=font(12),fill='#b8c3d0')
  sheet.save(here/'review'/f'{tier}.jpg',quality=91,subsampling=0)
 (here/'review'/'render-checks.json').write_text(json.dumps(qa,indent=2)+'\n')
