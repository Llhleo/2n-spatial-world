"""Authored solid sculptures for official Florr inventory art. Run from kit root after fetching hash-pinned sources.
No planes, alpha-cut cards, sprites, flat caps or straight SVG extrusions. Front/back are independent 3D profiles.
Use system Python with scipy/numpy/Pillow and librsvg/pycairo. Geometry dimensions in normalized local image units."""
from pathlib import Path
import sys,struct,json,io,hashlib
import numpy as np
from scipy import ndimage as nd
from PIL import Image
from xml.etree import ElementTree as E
from refs import raster
N=92;T=560
names='golden-leaf cogwheel monstera mecha-antennae laser domino bandage pharaoh-crown totem triangle electric-web blood-sacrifice sawblade clay dust broccoli lentil dead-leaf soul-splitter paranormal-goggles bean champion-crown fossil crystal-shard'.split()
g={'single':None,100:[[0,1,2],[3,4,5]],103:[[1,2],[3,4]],104:[list(range(1,11))],111:[[0],[1],[2]],112:[[0,1],[2,3]],115:[list(range(4)),list(range(4,8))],116:[list(range(1,10))],118:[[1,2,3,4]]}
def hash(b):return hashlib.sha256(b).hexdigest()
def gray(s):return np.array(s.getchannel('A'))
def sample(a,x,y):return nd.map_coordinates(a.astype('f4'),[y,x],order=1,mode='nearest')
def mesh_grid(A,threshold=.5):
 # Cut an alternating triangular lattice at the measured, anti-aliased 50% alpha isocontour. Shared
 # contour vertices ensure the underside returns to the same welded rim round finger tips and apertures.
 xy=np.stack(np.meshgrid(np.linspace(0,T-1,N),np.linspace(0,T-1,N)),axis=-1).reshape(-1,2);mask=A>int(A.max()*threshold);field=nd.distance_transform_edt(mask)-nd.distance_transform_edt(~mask);field=np.sign(field)*(np.maximum(np.abs(field)-1,0.0)+.5)+.5*(A.astype(float)/max(1,A.max())-threshold);v=sample(field,*xy.T).astype(float)
 p=np.arange(N*N).reshape(N,N);a,b,c,d=p[:-1,:-1],p[:-1,1:],p[1:,:-1],p[1:,1:];tri=np.stack([np.stack([a,b,c],-1),np.stack([b,d,c],-1)],axis=2).reshape(-1,3)
 n=(v[tri]>0).sum(1);faces=tri[n==3].tolist();border={};new=[]
 def cut(a,b):
  key=(min(a,b),max(a,b))
  if key not in border:
   ratio=v[a]/(v[a]-v[b]);border[key]=len(xy)+len(new);new.append(xy[a]+(xy[b]-xy[a])*np.clip(ratio,0.00005,.99995))
  return border[key]
 for f in tri[(n>0)&(n<3)]:
  pol=[]
  for a,b in zip(f,np.roll(f,-1)):
   if v[a]>0:pol.append(a)
   if (v[a]>0)!=(v[b]>0):pol.append(cut(a,b))
  faces+= [[pol[0],pol[k],pol[k+1]] for k in range(1,len(pol)-1)]
 faces=np.array(faces);idx,ix=np.unique(faces,return_inverse=True);return np.r_[xy,new][idx],ix.reshape(-1,3),idx>=len(xy)
def ref(i,els=None):
 s=raster(i,els,size=900)
 return s
def cubeart(i,els,box):
 return ref(i,els).resize((T,T),Image.Resampling.LANCZOS,tuple(map(float,box)))
def bounds(im):
 x,y,X,Y=im.getbbox();u=max(X-x,Y-y)*1.070;cx=(x+X)/2;cy=(y+Y)/2;return (cx-u/2,cy-u/2,cx+u/2,cy+u/2)
def shape(i,j,x,y,d,ink,layer,loc):
 # d = distance to nearest edge including cutouts. x,y are centered GLOBAL icon coordinates. y is UP.
 bevel=lambda w:np.sqrt(np.clip(1-(1-np.clip(d/w,0,1))**2,0,1))
 cap=lambda w: np.sqrt(np.maximum(0,1-(1-np.clip(d/w,0,1))**2))
 ed=lambda w:np.clip(d/w,0,1)
 r=np.hypot(x,y);angle=np.arctan2(y,x);q=0.;h=0.;b=0.;z=0.;lx,ly=loc; R,G,B=ink.T
 if i==98: # machined treads, raised inner boss, recessed outer wheel and an open bore
  h=(.065+.055*np.exp(-((r-.170)/.045)**2)+.010*np.cos(8*angle)*ed(.06))*bevel(.025);b=(.050+.038*np.exp(-((r-.16)/.055)**2))*bevel(.025)
 elif i in [99,114]: # Golden Leaf surface law from 2n companion variant: S curl, transverse fold, raised midrib
  if i==114:u=.54*x+.84*y;w=-.84*x+.54*y
  else:u=.81*x+.58*y;w=-.58*x+.81*y
  z=.072*np.sin(5.2*u)+.13*u*w-.065*w*w
  h=(.043+.05*(1-np.exp(-d/.095))+.014*np.exp(-((w+.015)/.075)**2)+.010*ed(.05)*(layer([3]) if i==99 else layer([3])))*bevel(.036)
  b=(.025+.030*(1-np.exp(-d/.095)))*bevel(.036)
 elif i==100:
  bulb=layer([1,2] if j==0 else [4,5]);h=.062*cap(.055)*(1+.75*bulb);b=.047*cap(.055)*(1+.8*bulb);z=.17*y+.070*np.cos(4*y)+.025*(j-.5)
 elif i==101:
  # Visible emitter and its translucent analytic beam separated before sculpting.
  if j==0:h=.072*bevel(.037)+.013*ed(.08);b=.084*bevel(.053)
  else:h=.033*cap(.04);b=.025*cap(.04);z=-.012
 elif i==102: # domino with physically inset pips and scored median
  dots=layer(list(range(2,10)));h=(.074-.034*dots+.005*(1-3*r*r))*bevel(.024);b=.055*bevel(.028);z=.012*x*y
 elif i==103: # wrapped linen, conforming around invisible head without making the preview guide a sphere
  z=.31*np.sqrt(np.maximum(.008,1-(x/.49)**2))-.09 + .026*j +.03*y
  h=(.014+.009*ed(.03)+.003*np.cos(22*x+11*y))*bevel(.010);b=(.012+.008*ed(.03))*bevel(.012)
 elif i==104:
  z=.28*np.sqrt(np.maximum(.01,1-(x/.475)**2))-.11-.025*y;gold=layer([5,6]);cobra=layer([7,8,9,10]); h=(.036+.020*gold+.052*cobra+.021*np.cos(13*x)*np.clip(y,0,.5))*bevel(.024);b=.032*bevel(.024)
 elif i==105:
  z=.03*y+.03*x*y;eye=layer([6,7]);h=(.092+.037*ed(.17)-.037*eye+.025*layer([2,3,4,5]))*bevel(.070);b=.115*cap(.15)
 elif i==106:
  h=(.045+.26*np.minimum(d,.21))*bevel(.025);b=.080*cap(.13)
 elif i==107:
  h=(.075+.070*ed(.18)+.012*np.cos(5*angle)*np.clip((r-.10)*4,0,1)*ed(.07))*bevel(.07);b=.10*cap(.15);z=.13*r*r
 elif i==108: # fluid pear shape, taper continuously to the tip; asymmetry under the meniscus
  h=.235*cap(.27)*(1-.32*y);b=.20*cap(.27)*(1-.26*y);z=.09*y*y
 elif i==109: # alternating sharpened teeth; rolled inner bearing
  h=(.022+.015*ed(.14)+.036*np.exp(-((r-.151)/.033)**2))*bevel(.065);b=(.019+.012*ed(.16)+.03*np.exp(-((r-.15)/.027)**2))*bevel(.062)
 elif i==110: # clay nodule: intersections of chipped erosion planes, asymmetric bottom
  planes=np.minimum.reduce([.42+.70*x-.19*y,.34-.60*x-.42*y,.41+.31*x+.62*y,.205+.065*x-.035*y]);h=np.maximum(.03,planes)*bevel(.05)
  b=np.maximum(.03,np.minimum.reduce([.33-.51*x+.45*y,.28+.37*x-.36*y,.167-.088*x]))*bevel(.062);z=.034*x-.029*y
 elif i==111:
  h=(.035+.46*d)*bevel(.026);b=(.029+.41*d)*bevel(.028);z=[.045,-.038,.012][j]+.055*x-.021*y
 elif i==112:
  if j==0:h=.094*cap(.11);b=.077*cap(.10);z=.044*y-.01
  else:
   centers=[(-.24,.231),(.015,.205),(.244,.02)]
   peaks=np.maximum.reduce([np.sqrt(np.maximum(0,1-((x-a)/.25)**2-((y-bb)/.265)**2)) for a,bb in centers]);h=(.099+.087*peaks)*bevel(.09);b=.128*cap(.14);z=.034
 elif i==113:h=.142*cap(.37);b=.128*cap(.37);z=.02*x+.025*y*y
 elif i==115:
  h=(.117+.028*ed(.15)+.011*ed(.06)*layer([j*4+2,j*4+3]))*bevel(.064);b=.126*cap(.17);z=.046*j+.065*x+.03*y
 elif i==116:
  lenses=layer([7,8]);rivet=layer([9]);strap=layer([3,4,5,6]);z=.085*(1-4*x*x)-.015
  h=(.060+.052*lenses+.015*rivet-.023*strap)*bevel(.016);b=(.052+.03*lenses)*bevel(.033)
 elif i==117:
  seam=layer([1,2]);h=(.207-.039*seam)*cap(.22);b=.188*cap(.23);z=.047*x+.072*y*y
 elif i==118:
  # curved metal circlet with bezels and convex rubies; each gem projects beyond its seat
  z=.31*np.sqrt(np.maximum(.015,1-(x/.49)**2))-.13;gems=layer([3,4]);h=(.025+.035*gems)*bevel(.019);b=.020*bevel(.021)
 elif i==119:
  # Arched cranium, taper toward the snout, depressed nasal and temporal cavities and jaw suture
  cav=layer([3,4,5,6,7,8]);jaw=layer([2,10]);h=(.129+.090*(x+.48)-.047*cav-.021*jaw)*cap(.115);b=(.079+.078*(x+.5))*cap(.15);z=.04*y+.03*x
 elif i==120:
  # A hexagonal bipyramid with a long hexagonal prism between the two crowns.
  # Piecewise-linear crystal planes meet at the ridge rather than a smooth, domed lens.
  a=np.maximum(0,1-np.abs(x)/.225);tip=np.maximum(0,np.minimum((.465-y)/.140,(y+.465)/.142));u=np.minimum(a,tip)
  h=(.026+.153*u)*ed(.026);b=(.022+.145*np.minimum(np.maximum(0,1-abs(x+.013)/.232),tip))*ed(.025)
 return z+h,z-b
def laser(j):
 key='101-laserpart'+str(j);p=E.parse('sources/101.svg');gr=list(p.getroot())[1]
 for k,e in enumerate(list(gr)):
  if (k<3)!=(j==1):gr.remove(e)
 p.write('sources/'+key+'.svg')
 return ref(key)
def norms(p,t):
 v=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);n=np.zeros_like(p)
 for j in range(3):np.add.at(n,t[:,j],v)
 return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-13)
def return_band(i,union,box,slot=0):
 # A physical half-circumference return behind the face. The original thumbnail has no
 # rear view; keep it within the opaque frontal silhouette, never model the dark head guide.
 A=np.array(union.resize((T,T),Image.Resampling.LANCZOS,box))[:,:,3]
 tube=[];steps=96;around=12
 w,theta,start,reach,goal,c=(.425,.40,0.,.43,.555,[190,180,127]) if i==103 else (.39,.30,-.035,.44,.24,[42,43,132]) if i==104 else (.435,.20,-.02,.54,.46,[39,40,34]) if i==116 else (.395,.20,-.005,.48,.64,[192,164,14])
 if i==103 and slot==1: w,start,reach,goal,c=.34,.065,.34,.16,[203,192,136]
 if i==103 and slot==2: w,start,reach,goal,c=.30,.085,.30,.84,[204,192,140]
 # ellipse tangent along depth at both ends; bridge ends are buried in front metal / cloth
 for ix,t in enumerate(np.linspace(0,np.pi,steps)):
  x=-w*np.cos(t);col=A[:,int((x+.5)*T)]>190;rows=np.flatnonzero(col);chunks=np.split(rows,np.where(np.diff(rows)>1)[0]+1)
  chunks=[s for s in chunks if len(s)>4];seg=min(chunks,key=lambda s:abs(np.clip(int(T*goal),s[0],s[-1])-T*goal))
  ty=np.clip(goal*T,seg[0]+min(9,len(seg)/2),seg[-1]-min(9,len(seg)/2));Y=.5-ty/T
  z=start-reach*np.sin(t)+.10*np.cos(t)**6
  thick=min(.021,(seg[-1]-seg[0])/T*.30);tangent=np.array([w*np.sin(t),0,-reach*np.cos(t)])
  side=np.array([-tangent[2],0,tangent[0]]);side/=np.linalg.norm(side)
  for a in np.arange(around)*np.pi*2/around:
   pt=np.array([x,Y,z])+np.array([0,thick*np.sin(a),0])+side*.007*np.cos(a)
   tube.append(pt)
 tris=[]
 for ix in range(steps-1):
  for a in range(around):
   b=(a+1)%around;k=ix*around;l=k+around;tris.extend([[k+a,k+b,l+a],[k+b,l+b,l+a]])
 for k,reverse in [(0,True),((steps-1)*around,False)]:
  center=len(tube);tube.append(np.mean(tube[k:k+around],axis=0))
  for a in range(around):
   f=[center,k+a,k+(a+1)%around];tris.append(f[::-1] if reverse else f)
 p=np.array(tube)
 # Smooth only the return band's y centerline, keeping sleeve cross-sections intact.
 ring=p[:steps*around].reshape(steps,around,3);yc=ring[:,:,1].mean(1);shift=nd.gaussian_filter1d(yc,3.5,mode='nearest')-yc
 if i==116:ring[:,:,1]+=shift[:,None];p[-2,1]+=shift[0];p[-1,1]+=shift[-1]
 f=np.array(tris);vol=(p[f[:,0]]*np.cross(p[f[:,1]],p[f[:,2]])).sum();f=f if vol>0 else f[:,::-1];n=norms(p,f)
 return (p,n,f,np.ones((len(p),2))*.5,Image.new('RGB',(8,8),tuple(c)),9+slot)

def generate(i,basename,slug=None):
 name=slug or names[i-97];els=g.get(i,[None]);els=[None,None] if i==101 else els
 if str(basename) in ["115_8","115_9"]:els=[list(range(a,a+4)) for a in (0,4,8)]
 images=[laser(j) if i==101 else ref(basename,s) for j,s in enumerate(els)];union=Image.new('RGBA',images[0].size)
 for im in images:union.alpha_composite(im)
 box=bounds(union);union.resize((T,T),Image.Resampling.LANCZOS,box).save('evidence/%s-reference.png'%str(basename).zfill(3))
 pieces=[];refhash=hash(Path('sources/%s.svg'%basename).read_bytes())
 for j,(el,im) in enumerate(zip(els,images)):
  a=np.array(im.resize((T,T),Image.Resampling.LANCZOS,box));A=a[:,:,3];pts,tri,border=mesh_grid(A,.13 if i==101 and j==1 else .5);x,y=pts.T;inside=A>int(A.max()*.5);d=sample(nd.distance_transform_edt(inside),x,y)/T;d[border]=0
  color=a[np.minimum(T-1,np.rint(y).astype(int)),np.minimum(T-1,np.rint(x).astype(int)),:3]
  def layer(el):return sample(nd.gaussian_filter(np.array(cubeart(basename,el,box))[:,:,3].astype(float)/255.,T/(110 if i in (115,116,117,119) else 390)),x,y)
  X=(x+.5)/T-.5;Y=.5-(y+.5)/T;zf,zb=shape(i,j,X,Y,d,color,layer,(0,0));zf=np.broadcast_to(zf,X.shape).copy();zb=np.broadcast_to(zb,X.shape).copy()
  if i==108:
   # Water-drop axial cross-sections: each lateral profile is a true ellipse, not a distance ridge.
   rows=np.any(inside,axis=1);lx0=np.argmax(inside,axis=1);rx0=T-1-np.argmax(inside[:,::-1],axis=1);rf=np.flatnonzero(rows)
   left=np.interp(y,rf,lx0[rows]);right=np.interp(y,rf,rx0[rows]);rad=np.maximum(.5,(right-left)/2);qx=(x-(right+left)/2)/rad
   bulge=rad/T*np.sqrt(np.clip(1-qx*qx,0,1));center=.08*Y*Y;zf=center+.70*bulge;zb=center-.62*bulge
  zf[border]=(zf[border]+zb[border])*.5;zb[border]=zf[border]
  # Tiny ring width is physical at cusp; resolve isolated interior zero values after sampling.
  tight=(zf-zb<.0003)&~border;zf[tight]+=.00018;zb[tight]-=.00018
  p=np.r_[np.c_[X,Y,zf],np.c_[X[~border],Y[~border],zb[~border]]];bk=np.arange(len(X));bk[~border]=np.arange((~border).sum())+len(X);f=np.r_[tri[:,::-1],bk[tri]]
  # tip-only triangles with no interior vertex would double-cover the zero-thickness seam; remove both
  keep=~np.all(border[tri],axis=1);f=np.r_[tri[keep,::-1],bk[tri[keep]]]
  n=norms(p,f)
  # UV back chart has its own pigment and surface modulation, not mirrored artwork or label texture.
  valid=A>A.max()*.80;nearest=nd.distance_transform_edt(~valid,return_distances=False,return_indices=True);rgb=a[nearest[0],nearest[1],:3];al=np.full((T,T),255,'u1')
  if i==101 and j==1: 
   # effect rays have distinct measured alpha bands; dilate only into empty space
   near=nd.distance_transform_edt(A<8,return_distances=False,return_indices=True);rgb=a[near[0],near[1],:3];al=A[near[0],near[1]]
  if i==111:al[:]=127
  visual=np.dstack([rgb,al]);dom=np.median(a[(A>A.max()*.9),:3],axis=0)
  pigment={98:[135,127,106],99:[43,134,55],100:[24,22,24],101:([119,117,117] if j==0 else [243,10,10]),102:[231,230,225],103:[215,202,148],104:[54,55,151],105:[156,124,59],106:[224,224,227],107:[117,216,212],108:[220,37,39],109:[119,125,127],110:[166,115,99],111:[105,103,102],112:([46,151,57] if j==0 else [33,122,49]),113:[228,182,61],114:[116,117,115],115:[229,192,66],116:[52,67,37],117:[228,199,162],118:[218,183,16],119:[181,164,143],120:[24,178,181]}[i]
  rr=nd.distance_transform_edt(inside)/T;mix=np.clip(rr/.06,0,1)[:,:,None]
  if i in [103,104,111]:mix*=.56
  if i==100:mix*=np.where(rgb[:,:,0]>100,0.08,1.0)[:,:,None]
  shade=1-.07*np.exp(-rr/.08);back=np.clip((rgb*(1-mix)+np.array(pigment)*mix)*shade[:,:,None],0,255).astype('u1');bottom=np.dstack([back,al])
  uv=(pts+.5)/T;uv=np.r_[uv,uv[~border]];chart=np.repeat(np.arange(len(f))>=len(f)//2,3).astype(int);keys=f.ravel()+len(p)*chart;unique,ix=np.unique(keys,return_inverse=True);base=unique%len(p);uv=uv[base];uv[:,1]=(uv[:,1]+unique//len(p))/2
  pieces.append((p[base],n[base],ix.reshape(-1,3),uv,Image.fromarray(np.r_[visual,bottom]),j))
 if i in [103,104,116,118]:pieces.append(return_band(i,union,box))
 if i==103:pieces.extend(return_band(i,union,box,k) for k in (1,2))
 save(i,str(basename),name,refhash,pieces)
def save(i,basename,name,sha,pieces):
 js={'asset':{'version':'2.0','generator':'2n inventory atelier / double surface and authored volumes','extras':{'officialSource':'https://florr.io/petals/'+basename+'.svg','sourceSha256':sha,'front':'+Z','up':'+Y'}},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'images':[],'materials':[],'textures':[],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],'bufferViews':[],'accessors':[]};b=bytearray()
 def view(raw,target=None):
  b.extend(b'\0'*(-len(b)%4));v={'buffer':0,'byteOffset':len(b),'byteLength':len(raw)};b.extend(raw)
  if target:v['target']=target
  js['bufferViews'].append(v);return len(js['bufferViews'])-1
 def attr(a,t,dt,ct): 
  v={'bufferView':view(a.astype(dt).tobytes(),34963 if t=='SCALAR' else 34962),'componentType':ct,'type':t,'count':len(a)}
  if t=='VEC3':v.update(min=a.astype(dt).min(0).tolist(),max=a.astype(dt).max(0).tolist())
  js['accessors'].append(v);return len(js['accessors'])-1
 for p,n,fc,uv,im,j in pieces:
  k=len(js['nodes']);geom={'attributes':{'POSITION':attr(p,'VEC3','<f4',5126),'NORMAL':attr(n,'VEC3','<f4',5126),'TEXCOORD_0':attr(uv,'VEC2','<f4',5126)},'indices':attr(fc.flatten(),'SCALAR','<u2',5123),'material':k};buf=io.BytesIO();im.save(buf,'PNG',compress_level=4);jv=view(buf.getvalue());js['images'].append({'bufferView':jv,'mimeType':'image/png'});js['textures'].append({'source':k,'sampler':0})
  m={'name':name+' '+str(j+1),'pbrMetallicRoughness':{'baseColorTexture':{'index':k},'metallicFactor':.16 if i in [98,104,109,118] else .025,'roughnessFactor':.29 if i in [107,108,120] else .48 if i in [98,101,104,109,113,118] else .70}}
  if i==111 or i==101 and j==1:m['alphaMode']='BLEND'
  js['materials'].append(m);js['meshes'].append({'primitives':[geom]});js['nodes'].append({'name':name+' '+str(j+1),'mesh':k});js['scenes'][0]['nodes'].append(k)
 b.extend(b'\0'*(-len(b)%4));js['buffers']=[{'byteLength':len(b)}];s=json.dumps(js,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
 out=Path('models')/(basename.zfill(3)+'-'+name+'.glb');out.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(b),len(s),b'JSON')+s+struct.pack('<I4s',len(b),b'BIN\0')+b);print(out,out.stat().st_size,flush=True)
if __name__=='__main__':
 for i in list(map(int,sys.argv[1:])) or list(range(98,121)):generate(i,i)
