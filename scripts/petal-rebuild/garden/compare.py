"""Deterministic same camera/same object scale comparisons of actual exported GLBs. Not screenshots of florr.io."""
from garden_build import *
from ctypes import CDLL,c_int,c_void_p
from PIL import ImageDraw,ImageFont
d=CDLL(str(ROOT/os.getenv('GARDEN_RASTER','raster.so'))).draw
d.argtypes=[c_int,c_void_p,c_void_p,c_int,c_void_p,c_void_p,c_void_p,c_void_p,c_int,c_int,c_void_p]
def arrays(f):
 b=Path(f).read_bytes();L=int.from_bytes(b[12:16],'little');j=json.loads(b[20:20+L]);data=b[28+L:];mesh=j['meshes'][0]['primitives'][0]
 def view(i):
  v=j['bufferViews'][i];return data[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
 def acc(i):
  a=j['accessors'][i];dt={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']];return np.frombuffer(view(a['bufferView']),dt,offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 p,n,u=(acc(mesh['attributes'][k]) for k in ['POSITION','NORMAL','TEXCOORD_0'])
 idx=acc(mesh['indices']).reshape(-1,3);im=np.array(Image.open(io.BytesIO(view(j['images'][0]['bufferView']))).convert('RGB'))
 return p,n,u,idx,im
def render(path,k,yaw=0,pitch=0,N=512):
 p,n,u,idx,im=arrays(path);FR=np.array(SPEC[k][3]);UP=np.array(SPEC[k][4]);R=np.array([np.cross(UP,FR),UP,FR]).T
 a,b=np.deg2rad([yaw,pitch]);ry=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]);rx=np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]])
 m=R@ry@rx;p=(p@m)/SPEC[k][2];p=p*np.array([N*.79,-N*.79,1])+[N/2,N/2,0];n=n@m
 out=np.zeros((N,N,3),'u1')+[0,0,0];out[:]=[28,35,40];out=out.astype('u1');mask=np.zeros((N,N),'u1')
 P,Nn,U,I,T=[np.ascontiguousarray(v,dtype=t) for v,t in [(p,'f4'),(n,'f4'),(u,'f4'),(idx,'i4'),(im,'u1')]]
 d(N,out.ctypes.data,mask.ctypes.data,len(idx),I.ctypes.data,P.ctypes.data,Nn.ctypes.data,U.ctypes.data,T.shape[1],T.shape[0],T.ctypes.data)
 return Image.fromarray(out),Image.fromarray(mask)
def rawref(k,N):
 im=Image.open(REF/(k+'.png')).convert('RGBA');im=im.crop(im.getbbox())
 im.thumbnail((round(.79*N),round(.79*N)),Image.Resampling.LANCZOS);o=Image.new('RGB',(N,N),(28,35,40));off=((N-im.width)//2,(N-im.height)//2)
 o.paste(im,off,im);mask=Image.new('L',(N,N),0);mask.paste(im.getchannel('A'),off);return o,mask
def font(size,bold=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def main():
 W=205;h=213;left=125;s=Image.new('RGB',(left+W*6,65+h*4),(24,30,34));dr=ImageDraw.Draw(s)
 cols=['Official art','Before / front','After / front','Before / 55°','After / 55°','After / 90°']
 for i,c in enumerate(cols):dr.text((left+i*W+6,24),c,font=font(15,True),fill=(225,230,229))
 metrics={}
 for i,k in enumerate(SPEC):
  y=65+i*h;dr.text((12,y+82),k.title().replace('Goldenleaf','Golden Leaf'),font=font(16,True),fill=(220,230,227))
  obj=ROOT/'old'/(k+'.glb');rev=OUT/(k+'.glb')
  pairs=[rawref(k,512),render(obj,k),render(rev,k),render(obj,k,55,16),render(rev,k,55,16),render(rev,k,90,0)]
  for z,(im,ma) in enumerate(pairs):s.paste(im.resize((198,198),Image.Resampling.LANCZOS),(left+z*W,y))
  masks=[np.array(m)>127 for _,m in pairs[:3]]
  def iou(a,b):return round(float(np.sum(a&b)/np.sum(a|b)),5)
  metrics[k]={'old_front_iou':iou(masks[0],masks[1]),'new_front_iou':iou(masks[0],masks[2])}
 s.save(ROOT/'previews'/'garden-comparison.jpg',quality=94,subsampling=0)
 print(json.dumps(metrics,indent=2));(ROOT/'silhouettes.json').write_text(json.dumps(metrics,indent=2))
if __name__=='__main__':main()
