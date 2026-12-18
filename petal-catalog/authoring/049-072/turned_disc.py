"""Disc 72. Precisely turned hollow guard. Source radii 21.429 and 17.143,
revolved turned profile with eased inner lip, raised shoulders and underside groove."""
import numpy as np
from PIL import Image
from pathlib import Path
from pack import pack
def build():
 na=192;nb=38;i,j=np.mgrid[:na,:nb];t=i*2*np.pi/na;a=j*2*np.pi/nb
 rho=.9+.10*np.cos(a);sn=np.sin(a); # radial cross-section match 0.8 : 1
 z=.09*sn + .012*np.maximum(sn,0)**2*np.cos(a)-.010*np.maximum(-sn,0)**2*np.cos(4*a)
 p=np.stack([rho*np.cos(t),rho*np.sin(t),z],axis=-1);dt=np.roll(p,-1,0)-np.roll(p,1,0);da=np.roll(p,-1,1)-np.roll(p,1,1);n=np.cross(dt,da);n/=np.linalg.norm(n,axis=2)[:,:,None]
 idx=i*nb+j;f=np.stack([np.stack([idx,np.roll(idx,-1,0),np.roll(np.roll(idx,-1,0),-1,1)],axis=-1),np.stack([idx,np.roll(np.roll(idx,-1,0),-1,1),np.roll(idx,-1,1)],axis=-1)],axis=-2)
 uv=np.zeros((na,nb,2),float)+.5;im=Image.new('RGB',(16,16),(17,17,17));b=pack(p.reshape(-1,3),f.reshape(-1,3),n.reshape(-1,3),uv.reshape(-1,2),im,'Disc · turned guard',16);Path('models/072-disc.glb').write_bytes(b)
if __name__=='__main__':build()
