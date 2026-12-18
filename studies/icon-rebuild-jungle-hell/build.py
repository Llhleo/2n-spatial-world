"""Rebuild six closed, contoured meshes from pinned, caption-free item paths.
Debian 13 /usr/bin/python3: vtk, numpy, scipy, PIL, librsvg, libcairo.
Usage: python3 build.py REPO OUT [name ...]. No writes to REPO.
"""
from pathlib import Path
import xml.etree.ElementTree as E,copy,io,sys,struct,json,hashlib
import vtk,numpy as np
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
from PIL import Image
from scipy import ndimage as nd
from svgraster import raster
from compass_profile import compass
HERE=Path(__file__).resolve().parent
names={'bur':64,'compass':71,'peas':44,'tomato':60,'corruption':80,'darkmark':61}
neg={'compass','corruption','darkmark'}
def refs(name):
 root=E.parse(HERE/'source'/f'{name}.svg').getroot()
 # Official icons also carry outlined lettering as a final duplicated pair of paths.
 assert root[-2].get('stroke')=='#000' and root[-1].get('fill')=='#fff'
 root.remove(root[-1]);root.remove(root[-1]); 
 if name=='corruption':
  # Alpha is a 2D compositing style; use opaque graphite for stable instanced depth.
  root[0].attrib.update({'fill-opacity':'1','fill':'#777b83'})
 full=np.asarray(raster(E.tostring(root),1536))
 y,x=np.where(full[...,3]>127);cx=(x.max()+x.min()+1)/2;cy=(y.max()+y.min()+1)/2
 span=max(x.max()-x.min()+1,y.max()-y.min()+1)*1.09
 crop=(int(cx-span/2),int(cy-span/2),int(cx+span/2),int(cy+span/2));a=full[crop[1]:crop[3],crop[0]:crop[2]].copy()
 # Render each official paint path by itself for volumetric layer masks.
 g=next((el for el in root if el.tag.endswith('}g')),root);layers=[]
 for i,el in enumerate(g):
  if not el.tag.endswith('}path'):continue
  one=copy.deepcopy(root); gg=next((p for p in one if p.tag.endswith('}g')),one)
  for j in reversed(range(len(gg))):
   if j!=i:gg.remove(gg[j])
  ar=np.asarray(raster(E.tostring(one),1536))
  layers.append(ar[crop[1]:crop[3],crop[0]:crop[2],3].copy())
 return a,layers

def pack(p,f,n,uv,atlas,name,texture):
 b=bytearray();views=[]
 def add(data,t=None):
  b.extend(b'\0'*(-len(b)%4));v={'buffer':0,'byteOffset':len(b),'byteLength':len(data)};views.append(v);b.extend(data)
  if t:v['target']=t
  return len(views)-1
 idx=add(np.asarray(f,'<u2').tobytes(),34963);pos=add(np.asarray(p,'<f4').tobytes(),34962);nor=add(np.asarray(n,'<f4').tobytes(),34962);tex=add(np.asarray(uv,'<f4').tobytes(),34962)
 im=io.BytesIO();atlas.save(im,format='PNG',optimize=True);v=add(im.getvalue())
 acc=[{'bufferView':idx,'componentType':5123,'count':int(f.size),'type':'SCALAR'},{'bufferView':pos,'componentType':5126,'count':len(p),'type':'VEC3','min':p.astype('f4').min(0).tolist(),'max':p.astype('f4').max(0).tolist()},{'bufferView':nor,'componentType':5126,'count':len(n),'type':'VEC3'},{'bufferView':tex,'componentType':5126,'count':len(uv),'type':'VEC2'}]
 j={'asset':{'version':'2.0','generator':'2n icon reconstruction / relief surfaces'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0}],'meshes':[{'name':name,'primitives':[{'attributes':{'POSITION':1,'NORMAL':2,'TEXCOORD_0':3},'indices':0,'material':0}]}],'materials':[{'name':name+' pigment','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'roughnessFactor':.49 if name=='compass' else .7,'metallicFactor':.18 if name=='compass' else 0}}],'textures':[{'source':0}],'images':[{'bufferView':v,'mimeType':'image/png'}],'accessors':acc,'buffers':[{'byteLength':len(b)}],'bufferViews':views}
 js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4);b.extend(b'\0'*(-len(b)%4));return struct.pack('<4sII',b'glTF',2,28+len(js)+len(b))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(b),b'BIN\0')+b
def signed(mask,N):
 m=mask>127
 sdf=nd.distance_transform_edt(m)-nd.distance_transform_edt(~m)
 return np.asarray(Image.fromarray(sdf.astype('f4')).resize((N,N),Image.Resampling.BILINEAR))/(mask.shape[0]-1)
def profiles(name,ds,outer,x,y):
 # local coordinates are fractions of a padded, square icon crop
 clip=lambda a:np.clip(a,0,1)
 smooth=lambda a:clip(a)**2*(3-2*clip(a))
 def dome(d,r):return np.sqrt(clip((2.-clip(d/r))*clip(d/r)))
 def vol(d,top,back):return (d,top,back)
 if name=='peas':
  # Four actual rounded pea bodies, arranged and stacked in the original painter order.
  out=[]
  for i,s in enumerate(ds[::2]):
   radius=s.max();cap=dome(s,radius);shift=[-.010,-.003,.003,.010][i]
   out.append(vol(s,shift+.205*cap,shift-.205*cap))
  return out
 if name=='tomato':
  # Red fruit follows the source's asymmetric contour. Calyx conforms to that
  # dome but extends outside it on its own; there is no circular base plate.
  fruit=ds[-2]; leaf=ds[-1];r=fruit.max()
  h=.355*dome(fruit,r);cv=.35*dome(np.maximum(fruit+.009,.0),r)
  mid=np.unravel_index(np.argmax(ds[2]),x.shape); lx=x[mid];ly=y[mid]
  # gently rising outer sepals, continuous stem and a thickened central crown.
  lift=.035+.027*dome(leaf,.07)+.035*np.exp(-((x-lx)**2+(y-ly)**2)/.006)
  lfront=cv+lift
  # Calyx actually joins the fruit volume. No near-coplanar inner sheet
  # grazing the shoulder; the flared sepals still protrude past its outline.
  lback=np.maximum(.52*h-.026,-.021)
  return [vol(fruit,h,-.327*dome(fruit,r)),vol(leaf,lfront,lback)]
 if name=='bur':
  # Twelve scalloped lobes in the source, side fluting and separate central cushion.
  d=outer; q=ds[1];phase=np.arctan2(y-.5,x-.5);edge=dome(d,.212)
  rr=np.hypot(x-.5,y-.5)
  ripple=.022*(.5-.5*np.cos(12*phase))*(smooth((rr-.20)/.13))
  return [vol(d,.023+.091*edge+edge*ripple+.065*dome(q,.19),-.025-.104*edge)]
 if name=='corruption':
  # Real eye and nose channels. Cranial vault rises away from the teeth;
  # rolled inner and outer rims follow every contour of the skull path.
  d=outer;edge=dome(d,.055);vault=np.exp(-((x-.51)**2/.13+(y-.32)**2/.10))
  f=.018+edge*(.040+.083*vault)+.017*dome(d,.20)
  return [vol(d,f,-.018-edge*(.045+.045*vault))]
 if name=='darkmark':
  # Five closed points and all crossing strokes from the actual pentagram;
  # the icon's five cells are filled, not holes.
  d=outer;edge=dome(d,.052);rails=ds[1];rel=.038*dome(rails,.024)
  return [vol(d,.009+.033*edge+rel*edge,-.015-.038*edge)]
 # Compass: machined lip / recessed blue face / faceted needle / raised silver hub.
 d=ds[0];face=ds[1];needle=np.maximum(ds[2],ds[3]);hub=ds[4];edge=dome(d,.048)
 rim=.066*(1-smooth(face/.019));well=.046;nt=.007*smooth(needle/.007)+.055*dome(needle,.060)
 return [vol(d,.012+edge*(well+rim)+nt+.060*dome(hub,.052),-.012-.065*edge-.015*dome(d,.4))]

def create(name,repopath,out,display,al,layers):
 kind='hell' if name in ('corruption','darkmark') else 'jungle'
 oldpath=repopath/'public/assets'/(('companion-display') if display else kind+'-petals')/f'{name}.glb'
 old=oldpath.read_bytes();oj=json.loads(old[20:20+int.from_bytes(old[12:16],'little')]);prim=oj['meshes'][0]['primitives'][0];ac=oj['accessors'][prim['attributes']['POSITION']];oldlo=np.array(ac['min']);oldhi=np.array(ac['max']);cent=(oldhi+oldlo)/2
 orig=oldhi-oldlo
 if name=='compass':
  p,ff,n,uv,atlas=compass(orig,cent,display);ix=np.arange(len(p));f=ff;s=atlas.width
  # Different swatches may split otherwise identical geometric vertices; weld strictly
  # for the topology check. All three subassemblies are closed independent solids.
  _,w=np.unique(np.round(p,11),axis=0,return_inverse=True);geof=w[ff]
  return finish(name,repopath,out,display,oldpath,old,prim,oj,p,ix,f,n,uv,atlas,s,orig,geof)
 N=172 if display else 114; nz=N//2+1;zz=np.linspace(-.55,.55,nz,dtype='f4')
 outer=signed(al[:,:,3],N);ds=[signed(m,N) for m in layers]; yy,xx=np.mgrid[0:1:N*1j,0:1:N*1j]
 if name=='tomato':ds.extend([signed(np.maximum(layers[0],layers[1]),N),signed(np.maximum(layers[2],layers[3]),N)])
 field=np.full((nz,N,N),-3.,'f4')
 for d,top,back in profiles(name,ds,outer,xx,yy):
  piece=np.minimum(d[None],np.minimum(top[None]-zz[:,None,None],zz[:,None,None]-back[None]))
  np.maximum(field,piece,out=field)
 # Slightly round sharp shoulders without shrinking the narrow eye rims or stems.
 field=nd.gaussian_filter(field,(.42,.44,.44))
 img=vtk.vtkImageData();img.SetDimensions(N,N,nz);img.SetOrigin(0,0,zz[0]);img.SetSpacing(1/(N-1),1/(N-1),zz[1]-zz[0]);img.GetPointData().SetScalars(numpy_to_vtk(np.ascontiguousarray(field.ravel()),deep=True))
 iso=vtk.vtkFlyingEdges3D();iso.SetInputData(img);iso.SetValue(0,0.00013273);iso.ComputeNormalsOff();iso.Update()
 # Decimate the smooth volume before projecting UVs so there are no atlas seams
 # in the topology or collapsed faces on narrow motifs.
 raw=iso.GetOutput().GetNumberOfPolys();tgt={'bur':2100,'peas':2000,'tomato':3400,'compass':2700,'darkmark':2200,'corruption':2700}[name]*(3 if display else 1)
 if name=='darkmark':
  dec=vtk.vtkDecimatePro();dec.PreserveTopologyOn();dec.SplittingOff();dec.SetFeatureAngle(55)
 else:
  dec=vtk.vtkQuadricDecimation();dec.VolumePreservationOn()
 dec.SetInputConnection(iso.GetOutputPort());dec.SetTargetReduction(max(0,1-tgt/raw));dec.Update()
 mesh=dec.GetOutput(); pp=vtk_to_numpy(mesh.GetPoints().GetData()).astype('f8');ff=vtk_to_numpy(mesh.GetPolys().GetConnectivityArray()).reshape(-1,3).copy()
 # Subpixel landing on the iso-surface can leave degenerate triangles. Weld,
 # remove collapsed/duplicate faces, and retain only actual surface vertices.
 _,ii,inv=np.unique(pp,axis=0,return_index=True,return_inverse=True);pp=pp[ii];ff=inv[ff];tri=pp[ff];area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1);ff=ff[area>1e-18]
 _,uniq,repeats=np.unique(np.sort(ff,axis=1),axis=0,return_index=True,return_counts=True)
 # At a tangency a zero-thickness flap is a coincident pair with opposite
 # winding. Cancel both faces, not just one: keeping a single triangle leaves
 # two naked edges and one three-face edge. Odd multiplicity retains one.
 ff=ff[np.sort(uniq[repeats%2!=0])]
 for _ in range(25):
  e=np.concatenate([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]);_,lookup,k=np.unique(np.sort(e,1),axis=0,return_inverse=True,return_counts=True)
  val=k[lookup].reshape(3,-1).T;fins=((val==1).sum(1)>=2)&((val>2).any(1))
  if not fins.any():break
  ff=ff[~fins]
 # UVs from the pre-normalized image coordinate system (Y grows down).
 sx=-1 if name in neg else 1
 p=pp*np.array([sx,-1,sx]); bb=np.ptp(p,axis=0); orig=oldhi-oldlo; scale=max(orig[:2])/max(bb[:2])
 p-=.5*(p.max(0)+p.min(0));p*=np.array([scale,scale,orig[2]/bb[2]]);p+=cent
 # Outward winding in final glTF coordinates, including handedness change.
 def orient(p,f):
  q=p[f]; return np.einsum('ij,ij->i',q[:,0],np.cross(q[:,1],q[:,2])).sum()
 if orient(p,ff)<0:ff=ff[:,[0,2,1]]
 tri=p[ff];fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n=np.zeros_like(p)
 # angle-weighted normals compensate for strongly nonuniform QEM triangles.
 unit=fn/np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-20)
 for k in range(3):
  rel=tri[:,(k+1)%3]-tri[:,k];other=tri[:,(k+2)%3]-tri[:,k];ang=np.arctan2(np.linalg.norm(np.cross(rel,other),axis=1),np.einsum('ij,ij->i',rel,other));np.add.at(n,ff[:,k],unit*ang[:,None])
 n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-20)
 # Normals of the unsimplified continuous field, interpolated at the simplified
 # surface. In particular a perfectly planar dial must not inherit the radial
 # fan normals of neighboring long skinny triangles beside the metal rim.
 dz,dy,dx=np.gradient(field,zz[1]-zz[0],1/(N-1),1/(N-1))
 coords=[(pp[:,2]-zz[0])/(zz[1]-zz[0]),pp[:,1]*(N-1),pp[:,0]*(N-1)]
 sidegrad=-np.column_stack([nd.map_coordinates(g,coords,order=1,mode='nearest') for g in [dx,dy,dz]])
 sidegrad*=np.array([sx/scale,-1/scale,sx*bb[2]/orig[2]])
 slen=np.linalg.norm(sidegrad,axis=1);good=slen>1e-8;n[good]=sidegrad[good]/slen[good,None]
 # Mirrored back island with plain metal or uncrowned fruit; front uses exact
 # original pigmentation. Alpha is used to create geometry, never a quad.
 s=1024 if display else 512;rgb=al[:,:,:3].copy();mask=al[:,:,3]>127
 near=nd.distance_transform_edt(~mask,return_distances=False,return_indices=True);rgb[~mask]=rgb[tuple(near[:,~mask])]
 back=rgb.copy()
 if name=='compass':
  back[:]=[153,160,166]
 elif name=='tomato':
  green=back[:,:,1]>back[:,:,0];back[green]=[214,41,42]
 elif name=='corruption':
  back[:]=[105,110,117]
 else:back=np.uint8(back*.95)
 atlas=Image.new('RGB',(s,s));atlas.paste(Image.fromarray(rgb).resize((s//2,s),Image.Resampling.LANCZOS));atlas.paste(Image.fromarray(back).resize((s//2,s),Image.Resampling.LANCZOS),(s//2,0))
 # Split only UV seams. Both islands point into generously dilated edge colors.
 isback=(unit[:,2]*sx<-.09);ids=np.unique(np.stack([ff,ff*0+isback[:,None]],axis=-1).reshape(-1,2),axis=0,return_inverse=True);key,f=ids;f=f.reshape(-1,3);ix=key[:,0];uv=np.stack([.5*(pp[ix,0]+key[:,1]),pp[ix,1]],1)
 return finish(name,repopath,out,display,oldpath,old,prim,oj,p,ix,f,n,uv,atlas,s,orig,ff)
def finish(name,repopath,out,display,oldpath,old,prim,oj,p,ix,f,n,uv,atlas,s,orig,ff):
 assert len(ix)<65536 and np.all(np.isfinite(n[ix])) and np.linalg.norm(n[ix],axis=1).min()>.998
 path=out/oldpath.relative_to(repopath);path.parent.mkdir(parents=True,exist_ok=True);b=pack(p[ix],f,n[ix],uv,atlas,name,s);path.write_bytes(b)
 # Verify topological closure on seam-welded geometric IDs (not raw UV splits).
 edge=np.concatenate([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]);_,cnt=np.unique(np.sort(edge,1),axis=0,return_counts=True)
 return dict(name=name,tier='display' if display else 'ground',reference=names[name],src_sha256=hashlib.sha256((HERE/'source'/f'{name}.svg').read_bytes()).hexdigest(),path=str(oldpath.relative_to(repopath)),size_bytes=len(b),old_bytes=len(old),old_triangles=oj['accessors'][prim['indices']]['count']//3,triangles=len(f),vertices=len(ix),texture_size=[s,s],boundary_edges=int(sum(cnt==1)),nonmanifold_edges=int(sum(cnt>2)),old_extents=orig.tolist(),new_extents=np.ptp(p,axis=0).tolist(),original_max_scale_ratio=float(max(np.ptp(p,axis=0))/max(orig)))
if __name__=='__main__':
 repo,out=map(Path,sys.argv[1:3]);items=[]
 for name in (sys.argv[3:] or list(names)):
  a,ls=refs(name)
  for display in ([False,True] if name!='bur' else [False]):
   rec=create(name,repo,out,display,a,ls);items.append(rec);print(name,rec['tier'],rec['triangles'],rec['boundary_edges'],rec['nonmanifold_edges'],flush=True)
 (HERE/'review'/('metrics-'+('-'.join(sys.argv[3:]) or 'all')+'.json')).write_text(json.dumps(items,indent=2)+'\n')
