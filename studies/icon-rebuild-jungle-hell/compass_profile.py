"""Turned compass case, faceted needle and pivot. Dimensions come from the
Ultra compass face (ID 71_6), not the broken base icon. One indexed GLB draw."""
import numpy as np
from PIL import Image
def compass(orig,cent,display):
 # The source has a 20-unit outer radius, a 15.714-unit blue well and 4-unit pivot.
 # Read at: center (55,47.857); positive red tip (63.49,34.634).
 P=[];N=[];UV=[];F=[];s=1024 if display else 512
 palette=['#bdc3c7','#3498db','#e74c3c','#ecf0f1','#a7afb4','#7b878e']
 atlas=Image.new('RGB',(s,s))
 for i,col in enumerate(palette):atlas.paste(col,(i*s//len(palette),0,(i+1)*s//len(palette),s))
 def vert(p,n,k):P.append(p);N.append(n);UV.append(((k+.5)/len(palette),.5));return len(P)-1
 count=144 if display else 48
 def lathe(profile):
  # Profile winds from the center on the front to the back; each tuple carries the
  # next surface's palette entry. Analytic normals, including the completely flat dial.
  for i,(a,b) in enumerate(zip(profile,profile[1:])):
   r,z,k=a;R,Z,_=b
   dr=R-r;dz=Z-z
   def tangent(j):
    q=np.array(profile[j+1][:2])-profile[j][:2];return q/np.linalg.norm(q)
   t=tangent(i)
   def nn(t):return np.array([-t[1],t[0]])/np.linalg.norm(t)
   n0=nn(t+(tangent(i-1) if i>0 and np.dot(tangent(i-1),t)>.6 else t));n1=nn(t+(tangent(i+1) if i+2<len(profile) and np.dot(tangent(i+1),t)>.6 else t))
   rings=[]
   for rr,zz,n in [(r,z,n0),(R,Z,n1)]:
    if rr<1e-9:rings.append([vert((0,0,zz),(0,0,np.sign(n[1])),k)]*count);continue
    ri=[]
    for j in range(count):
     ang=2*np.pi*j/count;c=np.cos(ang);ss=np.sin(ang);ri.append(vert((rr*c,rr*ss,zz),(n[0]*c,n[0]*ss,n[1]),k))
    rings.append(ri)
   a0,a1=rings
   for j in range(count):
    l=(j+1)%count
    if R>0:F.append([a0[j],a1[j],a1[l]])
    if r>0:F.append([a0[j],a1[l],a0[l]])
 lathe([(0,.105,1),(.74,.105,1),(.77,.106,1),(.785,.111,0),(.795,.14,0),(.812,.162,0),(.836,.176,0),(.87,.18,0),(.93,.18,0),(.972,.164,0),(.994,.135,0),(1,.105,0),(1,-.114,0),(.991,-.143,0),(.966,-.165,4),(.924,-.179,4),(.77,-.179,4),(0,-.179,4)])
 # The two half-diamonds meet at the hub. A shallow longitudinal fold gives
 # a crisp central highlight without inventing any cardinal markings.
 tx,ty=(63.49-55)/20,(47.857-34.634)/20;v=np.array([tx,ty]);n=np.array([-ty,tx]);n*=.284/np.linalg.norm(n)
 def side(q,idx,k):
  a,b,c=[np.array(q[j]) for j in idx];u=np.cross(b-a,c-a);u/=np.linalg.norm(u);F.append([vert(q[j],u,k) for j in idx])
 tip1=(*v,.142);tip2=(*(-v),.142);left=(*n,.154);right=(*(-n),.154)
 hoop=[tip1,left,tip2,right];q=[*hoop,(0,0,.215),*[(p[0],p[1],.122) for p in hoop]]
 for i in range(4):
  j=(i+1)%4;k=2 if i in (0,3) else 3;side(q,[i,j,4],k);side(q,[i,i+5,j+5],k);side(q,[i,j+5,j],k)
 side(q,[5,8,7],4);side(q,[5,7,6],4)
 lathe([(0,.302,0),(.09,.302,0),(.145,.291,0),(.176,.275,0),(.192,.251,0),(.199,.222,0),(.199,.182,4),(.185,.16,4),(0,.16,4)])
 p=np.asarray(P,dtype='f8');n=np.asarray(N,dtype='f8');fac=np.array([-max(orig[:2])/2,max(orig[:2])/2,-orig[2]/np.ptp(p[:,2])]);p-=.5*(p.max(0)+p.min(0));p*=fac;p+=cent;n/=abs(fac);n*=np.sign(fac);n/=np.linalg.norm(n,axis=1,keepdims=True);return p,np.asarray(F),n,np.asarray(UV),atlas
