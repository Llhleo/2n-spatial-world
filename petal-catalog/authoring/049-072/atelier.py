"""Per-species analytic envelopes, assembled in 3D. Faceted shells, fruits, bones,
fibres, windings and turned components use distinct profiles. +Y up / +Z front."""
from pathlib import Path
import xml.etree.ElementTree as E,copy,json,sys,time,hashlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from vtkmodules.vtkCommonDataModel import vtkImageData
from vtkmodules.vtkFiltersCore import vtkFlyingEdges3D, vtkDecimatePro
from vtkmodules.util.numpy_support import numpy_to_vtk,vtk_to_numpy
from svgraster import raster
from pack import pack
names=['basil','orange','ant-egg','poo','relic','lotus','light-bulb','cotton','carrot','bone','plank','tomato','dark-mark','rubber','blood-stinger','bur','root','ankh','dice','talisman-of-evasion','battery','amulet','compass','disc']
designs={
49:'Three keeled basil blades in three directions with cupped laminae, rolled edges and raised midribs; adapted from Golden Leaf profile language.',
50:'Three round citrus bodies overlapping at different depths with three curled green leaves nestled against their peel.',
51:'Four complete rounded egg bodies assembled as a staggered clutch, not a four-lobed stamped plate.',
52:'Three stacked asymmetric coils: heavy bottom cushion, pinched middle and twisted tapered peak.',
53:'Four-point convex gold lens, opposed tent facets and thick center boss tapering into drawn horns.',
54:'Eight curled petal tips on an undulating rosette; raised center seed boss and a cupped calyx below.',
55:'Bulging lamp envelope with narrowing neck, raised filament, threaded metal base.',
56:'A round cotton boll with undulating lobes, shallow fibre clefts and asymmetric rear tufts.',
57:'Radially tapering carrot body with fine transverse growth ridges and an independent folded green crown.',
58:'Curved bone shaft, deeply rounded twin condyles on both ends with a recessed rear marrow groove.',
59:'Beveled hewn lumber with an incised face knot, sawn edges and a rippled reverse wood grain.',
61:'Five-point crossed sigil with raised casting lines over a sloping five-point gem and tapered ends.',
62:'Flexed eraser block; a heavily rounded rubber shoulder with dipped back, separate face and edge rolls.',
63:'Asymmetric triangular sting with a lengthwise cutting arris, pointed tip and fluted thick heel.',
64:'Round hooked burr seedpod with a domed central kernel and radially repeated barbs in two depth bands.',
65:'Crooked root with a thick cut foot, tapering shoot and longitudinal corkscrew bark flutes.',
66:'Cast ankh with raised shoulder, flared terminal and elliptical recessed eye under a bronze arch.',
67:'Rounded six-faced die: five inset front pips, two on the back and 1, 3, 4 and 6 inset on other faces.',
68:'Three swept gold blades with lifted leading edges and a green cabochon boss over a rear socket.',
69:'Cylindrical battery casing, copper shoulder and protruding silver contact. Colored bands wrap around its circumference.',
70:'Hexagonal gem in a stepped faceted setting with a raised polygonal table, bevels and pointed pavilion.',
72:'A genuinely perforated guard ring with a crowned outer lip, inner rounded edge and turned underside groove.'}
def layers(i,N):
 root=E.parse('private/%s-art.svg'%i).getroot();S=768
 full=np.asarray(raster(E.tostring(root),S));yy,xx=np.where(full[...,3]>127);w=max(np.ptp(xx)+1,np.ptp(yy)+1)*1.14
 x0=round((xx.max()+xx.min()-w)/2);y0=round((yy.max()+yy.min()-w)/2);w=round(w);crop=lambda a:a[y0:y0+w,x0:x0+w].copy()
 big=crop(full);masks=[]
 for j in range(len(root)):
  a=copy.deepcopy(root)
  for k in reversed(range(len(a))):
   if k!=j:a.remove(a[k])
  masks.append(crop(np.asarray(raster(E.tostring(a),S))[:,:,3]))
 rgb=big[:,:,:3].copy();inside=big[...,3]>127;near=nd.distance_transform_edt(~inside,return_distances=False,return_indices=True);rgb[~inside]=rgb[tuple(near[:,~inside])]
 m=big[:,:,3]
 return rgb,m,masks
def model(i):
 if i==72:
  from turned_disc import build
  return build()
 N=145;xy=np.linspace(-.5,.5,N); y,x=np.meshgrid(xy,xy,indexing='ij');r=np.hypot(x,y);t=np.arctan2(y,x);z=np.linspace(-.67,.67,151,dtype='f4')
 rgb,m,parts=layers(i,N)
 def sdf(aa):
  b=aa>127;d=nd.distance_transform_edt(b)-nd.distance_transform_edt(~b)
  return np.asarray(Image.fromarray(d.astype('f4')).resize((N,N),Image.Resampling.BILINEAR))/aa.shape[0]
 D=sdf(m);dd=[sdf(a) for a in parts]
 F=np.full((len(z),N,N),-3.,'f4')
 def piece(d,h,c=0,back=None):
  h=np.maximum(h,0);b=h if back is None else np.maximum(back,0);top=c+h;bot=c-b
  np.maximum(F,np.minimum(d[None],np.minimum(top[None]-z[:,None,None],z[:,None,None]-bot[None])),out=F)
 def union(*js):return sdf(np.maximum.reduce([parts[j] for j in js]))
 def ell(d,rad=None):
  if rad is None:rad=d.max()
  return np.sqrt(np.maximum(0,np.maximum(d,0)*(2*rad-np.minimum(np.maximum(d,0),rad))))
 def roundbevel(d,a):return np.sqrt(np.maximum(0,1-(1-np.clip(d/a,0,1))**2))
 def center(d):
  ys,xs=np.where(d>0);return (xy[xs.min()]+xy[xs.max()])/2,(xy[ys.min()]+xy[ys.max()])/2
 def frame(d):
  ids=np.argwhere(d>0);_,v=np.linalg.eigh(np.cov(ids.T));j=v[:,-1];cx,cy=center(d);return (x-cx)*j[1]+(y-cy)*j[0], (x-cx)*j[0]-(y-cy)*j[1]
 def g(a,b,q,s,v):return np.exp(-((a/q)**2+(b/s)**2))*v
 S=np.maximum(D,0);e=ell(D); ang=t
 if i==49:
  for j in range(3):
   d=union(j*2,j*2+1);u,v=frame(d);cu,cv=center(d);away=(x*cu+y*cv)/max(.01,np.hypot(cu,cv));rise=.08*np.sin(away*8)+.13*away**2+.07*v*np.sin(u*10);h=.018*roundbevel(d,.02)+ell(d)*.24
   piece(d,h,rise, h+.025*np.exp(-(v/.024)**2)*roundbevel(d,.018))
  piece(dd[6],.019*roundbevel(dd[6],.01),.047+.02*(x*x+y*y))
 elif i in (50,51,52):
  groups={50: [(0,1),(4,5),(8,9)],51:[(0,1),(2,3),(4,5),(6,7)],52:[(0,1),(2,3),(4,5)]}[i]
  for j,ids in enumerate(groups):
   d=union(*ids);cx,cy=center(d);u=x-cx;v=y-cy
   if i==50:
    piece(d,ell(d)*.85,(j-1)*.099,.80*ell(d));dl=union(ids[0]+2,ids[0]+3);a,b=frame(dl)
    piece(dl,ell(dl)*.35,.09+(j-1)*.099+.09*np.cos(a*13)+b*.28)
   elif i==51:piece(d,ell(d)*.91,(j-1.5)*.074,ell(d)*.96)
   else:piece(d,ell(d)*[.72,1.33,1.37][j],-.03*j+.034*np.sin(8*u),ell(d)*[.75,1.24,1.2][j])
 elif i==53:piece(D,.009+S*.82,0,.01+S*.68)
 elif i==54:
  # Radial undulation tips at different elevations; local thickness tapers out.
  pet=np.cos(8*(t+.08));cup=-.066+.21*(r/.45)**2+.045*pet*(r/.45)
  piece(D,.027*roundbevel(D,.021)+e*.095,cup,.022*roundbevel(D,.021)+e*.12+.057*np.exp(-(r/.16)**2))
  piece(dd[2],.048*roundbevel(dd[2],.05),-.006)
 elif i==55:
  glass=union(0,1,2); # cylindrical sections follow real envelope silhouette
  profile=np.max(np.where(glass>0,np.abs(x),0),axis=1)[:,None]
  h=np.sqrt(np.maximum(0,profile**2-x*x))*.91;piece(glass,h,0)
  neck=union(3,4);cp,cy=center(neck);a=np.max(np.where(neck>0,np.abs(x-cp),0),axis=1)[:,None]
  tube=np.sqrt(np.maximum(0,a*a-(x-cp)**2))*(.94+.047*np.cos(y*140))
  piece(neck,.015*roundbevel(neck,.016)+tube,0)
  piece(dd[2],.009*roundbevel(dd[2],.008),h)
 elif i==56:
  h=e*(.79+.09*np.cos(7*t+9*r)*r/.45)+g(x+.10,y-.09,.085,.13,.034)
  back=e*(.77+.17*np.sin(5*t+2*r)*r/.45)+(.043*np.cos(x*19)*np.sin(y*16))*roundbevel(D,.12);piece(D,h,0,back)
 elif i==57:
  d=union(2,3);u,v=frame(d);h=ell(d)*(.84+.038*np.cos(u*95+.6*np.sin(v*26)));piece(d,h,.035*np.sin(5*u)+.043*u)
  d=union(0,1);u,v=frame(d);piece(d,ell(d)*.46,.02*np.sin(u*18)+v*.22)
 elif i==58:
  u,v=frame(D);h=e*(.66+.40*np.abs(u)/.42);piece(D,h,.13*u*u-.08*np.sin(5*u),h-.018*np.exp(-(v/.025)**2)*roundbevel(D,.04))
 elif i==59:
  u,v=frame(D);be=roundbevel(D,.032);k=roundbevel(dd[2],.008)
  thick=.089*be+.014*np.cos(u*15+v*40)*be;piece(D,.101*be-.018*k,.025*u+.012*np.sin(9*u),thick)
 elif i==61:
  piece(D,.017*roundbevel(D,.022)+.26*S+.017*roundbevel(dd[1],.013),.045*(x*x-y*y)*4,.025*roundbevel(D,.016)+.21*S)
 elif i==62:
  u,v=frame(D);be=roundbevel(D,.062);piece(D,.142*be,.036*np.sin(5.6*u)+.038*(v/.35)**2,(.12+.031*np.sin(5*u))*be)
 elif i==63:
  taper=(.5-x);arr=np.maximum(0,1-np.abs(y*3.7))*.16*taper
  piece(D,.012*roundbevel(D,.018)+S*.65+arr*roundbevel(D,.13),.018*np.cos(y*9),S*.70+.018*roundbevel(D,.03))
 elif i==64:
  h=e*(.59+.16*(r/.45)*np.cos(12*t)**2);c=.024*(r/.45)*np.sin(12*t)
  piece(D,h,c,e*(.62+.12*(r/.45)*np.cos(12*t+1.1)));piece(dd[1],.105*roundbevel(dd[1],.12),.135)
 elif i==65:
  u,v=frame(D);crest=np.cos(21*v+10*u);piece(D,e*(.75+.13*crest),.055*np.sin(u*8),e*(.83+.10*np.cos(26*v-9*u)))
 elif i==66:
  h=.045*roundbevel(D,.034)+.45*S;raised=roundbevel(dd[1],.032);piece(D,h+.056*raised,.014*np.cos(t*2)*r,.046*roundbevel(D,.03)+.39*S)
 elif i==67:
  # Rounded cube, pip cups on six exterior faces. Face values on opposite sides total seven.
  U=.78338*x-.62157*y;V=.62157*x+.78338*y
  extent=np.max(np.abs(U[D>0]));a=extent;hh=(a-.018)+.018*roundbevel(D,.025);pip=np.zeros_like(x)
  for k in range(2,7):pip=np.maximum(pip,ell(dd[k])*.55)
  back=np.zeros_like(x)
  def spots(u,v,coords,pr):
   f=np.zeros(np.broadcast_shapes(u.shape,v.shape))
   for a_,b_ in coords:
    rr=((u-a_*a*.45)/pr)**2+((v-b_*a*.45)/pr)**2;f=np.maximum(f,np.maximum(0,1-rr)**1.5*.038)
   return f
  coords={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(-1,1),(1,-1),(1,1)],6:[(a_,b) for a_ in (-1,1) for b in (-1,0,1)]}
  back=spots(U,V,coords[2],.045)
  piece(D,hh-pip,0,hh-back)
  for k,Z in enumerate(z):
   if abs(Z)>a*.90:continue
   for v,u,face,sg in [(U,V,1,1),(U,V,6,-1),(V,U,3,1),(V,U,4,-1)]:
    h0=spots(u,np.array(Z),coords[face],.046)
    F[k]=np.minimum(F[k],a-sg*v-h0)
 elif i==68:
  h=.027*roundbevel(D,.027)+.21*S;sw=.068*np.sin(3*t+5*r)*(r/.43)
  piece(D,h,sw,.026*roundbevel(D,.03)+.24*S);piece(dd[2],.101*roundbevel(dd[2],.097),.045)
 elif i==69:
  for gidx,ids in enumerate(((0,1),(2,3),(4,5))):
   d=union(*ids);cx,cy=center(d);a=(x-cx)*.84125-(y-cy)*.54076 # across cylinder
   rad=max(abs(a[d>0].min()),abs(a[d>0].max()));h=np.sqrt(np.maximum(0,rad**2-a*a))*.92
   piece(d,h+.008*roundbevel(d,.015),0)
 elif i==70:
  raised=roundbevel(union(2,3),.043)
  piece(D,.024*roundbevel(D,.018)+np.minimum(.098,.46*S)+.034*raised,0,.023*roundbevel(D,.022)+.45*S)
 elif i==72:
  h=ell(D)*.90;turn=np.cos(112*r);piece(D,h+.008*roundbevel(D,.012),0,h*(.87+.15*turn))
 # Flying edges extracts the actual material boundary, not flat drawing layers.
 img=vtkImageData();img.SetDimensions(N,N,len(z));img.SetOrigin(-.5,-.5,z[0]);img.SetSpacing(1/(N-1),1/(N-1),float(z[1]-z[0]));img.GetPointData().SetScalars(numpy_to_vtk(F.ravel(),deep=True))
 iso=vtkFlyingEdges3D();iso.SetInputData(img);iso.SetValue(0,.0001618);iso.ComputeNormalsOff();iso.Update()
 dec=vtkDecimatePro();dec.SetInputConnection(iso.GetOutputPort());dec.PreserveTopologyOn();dec.SplittingOff();dec.SetFeatureAngle(66);dec.SetTargetReduction(max(0,1-6200/iso.GetOutput().GetNumberOfPolys()));dec.Update()
 me=dec.GetOutput();P=vtk_to_numpy(me.GetPoints().GetData()).copy().astype('f8');ff=vtk_to_numpy(me.GetPolys().GetConnectivityArray()).reshape(-1,3).copy()
 # UVs: painting carried by the front-facing material; surface/underside independently pigmented.
 pp=P.copy();P[:,1]*=-1;tri=P[ff]
 if np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()<0:ff=ff[:,[0,2,1]]
 tri=P[ff];fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);good=np.linalg.norm(fn,axis=1)>1e-16;ff=ff[good];fn=fn[good];norm=np.zeros_like(P)
 fn=fn/np.maximum(1e-20,np.linalg.norm(fn,axis=1))[:,None];tri=P[ff]
 for k in range(3):
  a=tri[:,(k+1)%3]-tri[:,k];b=tri[:,(k+2)%3]-tri[:,k];an=np.arctan2(np.linalg.norm(np.cross(a,b),axis=1),np.sum(a*b,1));np.add.at(norm,ff[:,k],fn*an[:,None])
 norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-24)
 # Each physical surface's painted reverse omits the 2-D rim graphic. Rear values for the die and bulb/battery are authored separately.
 near=nd.distance_transform_edt(m<128,return_distances=False,return_indices=True)
 pix=rgb.reshape(-1,3);colors,count=np.unique(pix[::4],axis=0,return_counts=True);main=colors[count.argmax()]
 base={49:[44,148,59],50:[233,173,56],51:[250,220,158],52:[89,54,4],53:[193,151,48],54:[188,100,192],55:[249,217,43],56:[225,220,216],57:[221,130,55],58:[235,227,215],59:[164,94,45],61:[149,24,32],62:[216,214,210],63:[127,15,21],64:[138,20,23],65:[155,94,48],66:[152,120,57],67:[238,236,228],68:[218,210,41],69:[53,53,53],70:[224,126,176],72:[24,23,26]}[i]
 backrgb=np.zeros_like(rgb);backrgb[:]=base
 gx,gy=np.meshgrid(np.linspace(-.5,.5,m.shape[1]),np.linspace(-.5,.5,m.shape[0]));R=np.hypot(gx,gy)
 if i in (50,57):
  green=(rgb[:,:,1]>rgb[:,:,0]);backrgb[green]=[42,140,56]
 if i==55:backrgb[(rgb[:,:,0]<150)&(rgb[:,:,2]>60)]=[82,82,82]
 if i==69:backrgb=np.uint8(np.asarray(rgb,dtype=float)*.91)
 if i==67:
  u=.78338*gx-.62157*gy;v=.62157*gx+.78338*gy
  for du,dv in ((-1,-1),(1,1)):backrgb[(u-du*extent*.45)**2+(v-dv*extent*.45)**2<.045**2]=[113,113,113]
 if i==59:backrgb=np.uint8(np.clip(backrgb.astype(float)+(2.8*np.sin(110*(gx*.81-gy*.59)+2.4*np.cos(gy*10)))[:,:,None],0,255))
 atlas=Image.new('RGB',(1024,512));atlas.paste(Image.fromarray(rgb).resize((512,512),Image.Resampling.LANCZOS),(0,0));atlas.paste(Image.fromarray(backrgb).resize((512,512),Image.Resampling.LANCZOS),(512,0))
 # Any surface visible to an orthographic +Z viewer must retain exact face art.
 rear=(fn[:,2]<-.008).astype(int)
 key,newff=np.unique(np.stack([ff,ff*0+rear[:,None]],axis=-1).reshape(-1,2),axis=0,return_inverse=True);ix=key[:,0];uv=np.c_[.5*(pp[ix,0]+.5+key[:,1]),pp[ix,1]+.5]
 stem='%03d-%s'%(i,names[i-49]);P*=2
 glb=pack(P[ix],newff.reshape(-1,3),norm[ix],uv,atlas,names[i-49],512);Path('models/'+stem+'.glb').write_bytes(glb)
 print(i,len(ff),len(glb),flush=True)
if __name__=='__main__':
 for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(49,73)):
  if i not in (60,71):model(i)
