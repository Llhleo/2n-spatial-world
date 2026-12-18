from glb import *
import sys,ctypes as c
from PIL import ImageFont,ImageDraw
from scipy.spatial.transform import Rotation
d=c.CDLL(str(Path(__file__).resolve().parent/'raster.so')).draw;d.argtypes=[c.c_int,c.c_void_p,c.c_void_p,c.c_int,c.c_void_p,c.c_void_p,c.c_void_p,c.c_void_p,c.c_int,c.c_int,c.c_void_p]
def render(p,n,u,f,im,yaw,pitch,size=520,center=None,span=None):
 cam=np.diag([-1,1,-1])@Rotation.from_euler('YX',[yaw,pitch],degrees=True).as_matrix();center=(np.min(p,axis=0)+np.max(p,axis=0))/2 if center is None else center;span=np.ptp(p,axis=0).max() if span is None else span
 p=(p-center)@cam/span*[size*.82,-size*.82,1]+[size/2,size/2,0];n=n@cam
 out=np.full((size,size,3),[32,37,42],dtype='u1');mask=np.zeros((size,size),'u1')
 P,N,U,F,T=[np.ascontiguousarray(v,t) for v,t in [(p,'f4'),(n,'f4'),(u,'f4'),(f,'i4'),(im,'u1')]]
 d(size,out.ctypes.data,mask.ctypes.data,len(f),F.ctypes.data,P.ctypes.data,N.ctypes.data,U.ctypes.data,T.shape[1],T.shape[0],T.ctypes.data)
 return Image.fromarray(out),mask
if __name__=='__main__':
 path=Path(sys.argv[1]);out=Path(sys.argv[2]);_,_,p,n,u,F,im=load(path);P,ii,inv,f,ids=graph(p,F);labels=ids[f[:,0]];order=sorted(np.unique(labels).tolist(),key=lambda j:np.flatnonzero(labels==j)[0]);size=455
 cams=[('Face',0,0),('Rim A',58,22),('Edge',90,0),('Underside',168,-33),('Rim B',-62,-22)]
 sheet=Image.new('RGB',(len(cams)*size,(36+size)*5+54),'#191f24');dr=ImageDraw.Draw(sheet);font=ImageFont.truetype('DejaVuSans.ttf',18);dr.text((12,14),f'Sand #26  |  {path.parent.name}  |  {out.stem}  |  individually framed grains',font=font,fill='white')
 for r,j in enumerate([None]+order):
  fs=F if j is None else F[labels==j];vs=np.unique(fs);q=p[vs];center=(q.max(0)+q.min(0))/2;span=np.ptp(q,axis=0).max()
  for c1,(lab,y,pt) in enumerate(cams):
   a,_=render(p,n,u,fs,im,y,pt,size*2,center,span);x=c1*size;yy=48+r*(36+size);sheet.paste(a.resize((size,size),Image.Resampling.LANCZOS),(x,yy+32));dr.text((x+9,yy+5),('Cluster' if j is None else 'Grain %s'%(r))+'  /  '+lab,font=font,fill='#e7d09f')
 sheet.save(out,quality=92)
