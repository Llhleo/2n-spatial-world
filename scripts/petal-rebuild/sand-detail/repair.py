"""Repair isolated inverted/folded decimation triangles; freeze all non-incident positions.
Usage: python repair.py <pinned-repo> <output-dir>. Inputs hash-checked. No retopology.
"""
from glb import *
from scipy.optimize import minimize
import sys,hashlib
expected={'companion-display':'d960fb7566a15949c75386e2e9b71fa4c5ea0e031f6280325cb9989c48cb856d','desert-petals':'ec5703ea6b32621f4b6b5346a588e8e4fbd7970f52558391ea997979bfb037ff'}
def normalize(x):return x/np.maximum(1e-22,np.linalg.norm(x,axis=-1,keepdims=True))
def faceN(P,f):return np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]])
def smoothN(P,f):
 h=faceN(P,f);a=np.zeros_like(P)
 for i in range(3):np.add.at(a,f[:,i],h)
 return normalize(a)
def repair(path,out):
 assert hashlib.sha256(path.read_bytes()).hexdigest()==expected[path.parent.name]
 head,data,p,n,u,F,im=load(path);P,ii,inv,f,ids=graph(p,F);Q=P.copy()*1000;N=n[ii].astype('f8')
 h=normalize(faceN(Q,f));bad=np.flatnonzero(((h[:,None,:]*N[f]).sum(2)<0).any(1));moved=set()
 # The faces identified by normal inversion are isolated; each sits in a single grain.
 # Minimize movement of their three corners subject to non-flipped, non-sliver constraints on the incident fan.
 for b in bad:
  vs=f[b];fs=np.where(np.isin(f,vs).any(1))[0];fan=f[fs];orig=Q[vs].copy();starts=Q[fan].copy();vcoords=np.argwhere(fan[:,:,None]==vs[None,None,:]);i,j,k=vcoords.T;normals=N[fan]
  def constraints(x):
   q=starts.copy();q[i,j]+=x.reshape(-1,3)[k];edges=q[:,[1,2,0]]-q;h=np.cross(edges[:,0],-edges[:,2]);a=np.linalg.norm(h,axis=1)
   # Original normals of the three corners detect the folds. Positive signed area relative to
   # each existing smooth normal avoids choosing a face on the wrong side of the local bevel.
   normChecks=(h[:,None,:]*normals).sum(2)-.10*a[:,None]
   # A small minimum altitude for *bad face only*, in mesh units ×1000.
   ix=np.flatnonzero(fs==b)[0];alt=a[ix]/np.linalg.norm(edges[ix],axis=1).max()
   return np.r_[normChecks.ravel(),alt-.022]
  bound=[(-3.,3.) for i0 in range(9)]
  for vi in range(3):
   for ax in range(3):
    if Q[vs[vi],ax] in [Q[:,ax].min(),Q[:,ax].max()]:bound[vi*3+ax]=(0.,0.)
  result=minimize(lambda x:.5*x@x,np.zeros(9),jac=lambda x:x,bounds=bound,constraints=[dict(type='ineq',fun=constraints)],method='SLSQP',options=dict(ftol=2e-13,maxiter=230))
  assert constraints(result.x).min()>-9e-7,(b,result.message,constraints(result.x).min())
  Q[vs]=orig+result.x.reshape(-1,3);moved.update(vs);print(path.parent.name,b,'max shift',float(np.linalg.norm(result.x.reshape(-1,3),axis=1).max()),flush=True)
 # UV charts use an affine projection of the original XY; move UV at the edited corners only,
 # preserving the existing grain tile and face/reverse assignment. Contacting layers stay distinct.
 origP=p.copy();order=sorted(np.unique(ids).tolist(),key=lambda j:np.flatnonzero(ids[f[:,0]]==j)[0])
 for j in order:
  for back in (False,True):
   mask=(ids[inv]==j)&((u[:,1]>.5)==back);edit=mask&np.isin(inv,list(moved));mat,*_=np.linalg.lstsq(np.c_[origP[mask,:2],np.ones(mask.sum())],u[mask],rcond=None)
   if edit.any():u[edit]+=(Q[inv[edit],:2]/1000-origP[edit,:2])@mat[:2,:]
 p[:]=(Q[inv]/1000).astype('f4');near=np.unique(f[np.isin(f,list(moved)).any(1)]);affected=np.isin(inv,near);PN=smoothN(p[ii].astype(float),f);n[affected]=PN[inv[affected]]
 assert np.max(abs(p.min(0)-origP.min(0)))==0 and np.max(abs(p.max(0)-origP.max(0)))==0
 dest=out/'public'/'assets'/path.parent.name/'sand.glb';dest.parent.mkdir(parents=True,exist_ok=True);__import__('shading').writeCreases(head,data,p,n,u,F,dest);print('Moved',len(moved),'effective positions;',affected.sum(),'normal corners')
if __name__=='__main__':
 repo=Path(sys.argv[1]);out=Path(sys.argv[2])
 for folder in expected:repair(repo/'public'/'assets'/folder/'sand.glb',out)
