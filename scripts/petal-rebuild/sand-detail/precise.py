"""Independent float64 broad-phase sweep + vectorized edge/triangle & coplanar SAT.
Compares exact weld positions; pairs sharing vertices are not self-intersection candidates.
"""
from glb import *
from sheet import render
from scipy.ndimage import label
import hashlib,sys
def hits(x,y):
 # returns longest segment for proper non-coplanar hits; positive projected area check for coplanar triangles
 vals=[];vld=[];eps=1e-11
 for j,k in [(x,y),(y,x)]:
  e1=k[:,1]-k[:,0];e2=k[:,2]-k[:,0]
  for i in range(3):
   a=j[:,i];seg=j[:,(i+1)%3]-a;s=a-k[:,0];q=np.cross(seg,e2);w=np.cross(s,e1);d=(e1*q).sum(1);ok=abs(d)>1e-18;den=np.where(ok,d,1);u=(s*q).sum(1)/den;v=(seg*w).sum(1)/den;t=(e2*w).sum(1)/den;vld.append(ok&(u>eps)&(v>eps)&(1-u-v>eps)&(t>eps)&(t<1-eps));vals.append(a+t[:,None]*seg)
 valid=np.stack(vld,axis=1);seglen=np.zeros(len(x));
 for i in range(6):
  for j in range(i+1,6):seglen=np.maximum(seglen,np.where(valid[:,i]&valid[:,j],np.linalg.norm(vals[i]-vals[j],axis=1),0))
 h=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);h/=np.linalg.norm(h,axis=1)[:,None];hc=np.max(np.abs(((y-x[:,0,None,:])*h[:,None,:]).sum(2)),axis=1)<1e-12
 for ix in np.where(hc)[0]:
  ax=np.argmax(abs(h[ix]));X=np.delete(x[ix],ax,axis=1);Y=np.delete(y[ix],ax,axis=1)
  edges=np.concatenate([np.roll(X,-1,axis=0)-X,np.roll(Y,-1,axis=0)-Y]);axes=edges[:,[1,0]]*[-1,1];axes/=np.linalg.norm(axes,axis=1)[:,None]
  u=X@axes.T;v=Y@axes.T
  if np.min(np.minimum(u.max(0),v.max(0))-np.maximum(u.min(0),v.min(0)))<=1e-12:hc[ix]=False
 return (seglen>1e-10)|hc,seglen,hc
def stats(path):
 head,data,p,n,u,F,im=load(path);P,ii,inv,f,ids=graph(p,F);span=np.ptp(P,0).max();tri=P[f];q=tri/span;mn=q.min(1);mx=q.max(1);order=np.argsort(mn[:,0]);pairs=[]
 for i,i0 in enumerate(order):
  j=order[i+1:np.searchsorted(mn[order,0],mx[i0,0],side='right')];j=j[((mn[j,1:]<=mx[i0,1:])&(mx[j,1:]>=mn[i0,1:])).all(1)];j=j[~(f[j,:,None]==f[i0][None,None,:]).any((1,2))];pairs.extend((min(int(i0),int(j0)),max(int(i0),int(j0))) for j0 in j)
 pairs=np.asarray(pairs);a,b=pairs.T;v,length,cp=hits(q[a],q[b]);same=ids[f[a,0]]==ids[f[b,0]];both=v&same
 ed=f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2);edges,idx,ct=np.unique(np.sort(ed,1),axis=0,return_inverse=True,return_counts=True);h=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);A=np.linalg.norm(h,axis=1);unit=h/A[:,None];volume=np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2]))/6.;vuv=u[F].astype('f8');uvarea=(vuv[:,1,0]-vuv[:,0,0])*(vuv[:,2,1]-vuv[:,0,1])-(vuv[:,2,0]-vuv[:,0,0])*(vuv[:,1,1]-vuv[:,0,1]);image,mask=render(p,n,u,F,im,0,0,1024);labels,num=label(mask==0);cen=int(labels[512,512]);uvseam={};order2=sorted(np.unique(ids).tolist(),key=lambda j:np.flatnonzero(ids[f[:,0]]==j)[0]);contacts={}
 for i,j in pairs[v&~same]:
  comb=sorted([order2.index(ids[f[i,0]])+1,order2.index(ids[f[j,0]])+1]);key=':'.join(map(str,comb));contacts[key]=contacts.get(key,0)+1
 return dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),triangles=len(f),renderVertices=len(p),geometryVertices=len(P),fourClosedGrains=len(np.unique(ids)),nonmanifoldOrBoundary=int(sum(ct!=2)),windingErrors=int(sum(np.bincount(idx,weights=np.sign(ed[:,1]-ed[:,0]))!=0)),zeroArea=int(sum(A<=0)),volumeEach=np.bincount(ids[f[:,0]],weights=volume).tolist(),eulerEach=(np.bincount(ids)-np.bincount(ids[edges[:,0]])+np.bincount(ids[f[:,0]])).tolist(),perGrainSameCrossings=pairs[both].tolist(),properLengthsFractionSpan=length[both].tolist(),sameGrainCoplanarOverlaps=int((both&cp).sum()),allCrossGrainPairs=int((v&~same).sum()),contactGrainPairs=contacts,centerSeeThrough=bool(cen and labels[0,0]!=cen),centerOpeningPixelsAt1024=int(np.sum(labels==cen)) if cen else 0,normalFacesWithCornerInward=int((((unit[:,None,:]*n[F]).sum(2))<0).any(1).sum()),maxNormalLengthError=float(abs(np.linalg.norm(n,axis=1)-1).max()),uvDegenerate=int((abs(uvarea)<1e-14).sum()),uvRange=[u.min(0).tolist(),u.max(0).tolist()],atlasWH=[im.shape[1],im.shape[0]],bounds=[P.min(0).tolist(),P.max(0).tolist()])
if __name__=='__main__':
 base,out=map(Path,sys.argv[1:3]);result={}
 for folder in ['companion-display','desert-petals']:
  for nm,path in [('before',base),('after',out)]:
   result[folder+'-'+nm]=stats(path/'public/assets'/folder/'sand.glb');print(folder,nm,{k:result[folder+'-'+nm][k] for k in ['perGrainSameCrossings','normalFacesWithCornerInward','contactGrainPairs']},flush=True)
 (out/'qa'/'precise.json').write_text(json.dumps(result,indent=2))
 # Fail fast when run as a regression, not merely record metrics.
 expected={'companion-display':(5,558),'desert-petals':(0,410)}
 for folder,(broken,contact) in expected.items():
  a=result[folder+'-before'];b=result[folder+'-after']
  assert len(a['perGrainSameCrossings'])==broken and b['perGrainSameCrossings']==[] and a['contactGrainPairs']==b['contactGrainPairs'] and b['allCrossGrainPairs']==contact
  assert b['bounds']==a['bounds'] and b['triangles']==a['triangles'] and b['atlasWH']==a['atlasWH']
  assert b['fourClosedGrains']==4 and b['eulerEach']==[2]*4 and min(b['volumeEach'])>0 and b['nonmanifoldOrBoundary']==b['windingErrors']==b['zeroArea']==0
  assert b['uvDegenerate']==b['normalFacesWithCornerInward']==0 and b['maxNormalLengthError']<1e-6 and b['centerSeeThrough'] and b['centerOpeningPixelsAt1024']==a['centerOpeningPixelsAt1024']
 assert result['companion-display-after']['triangles']>=2*result['desert-petals-after']['triangles']
