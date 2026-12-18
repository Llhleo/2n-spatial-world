from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
import struct,json,hashlib,numpy as np,sys
def h(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def aligned(p,S=300):
 im=Image.open(p).convert('RGBA');a=np.array(im.getchannel('A'));ys,xs=np.where(a>max(3,.44*a.max()));im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1));im=im.resize(tuple(max(1,round(x*(S-12)/max(im.size))) for x in im.size),Image.Resampling.LANCZOS);ret=Image.new('RGBA',(S,S));ret.paste(im,((S-im.width)//2,(S-im.height)//2));return np.array(ret)
def stats(path):
 dat=path.read_bytes();n=struct.unpack_from('<I',dat,12)[0];g=json.loads(dat[20:20+n]);b=dat[28+n:]
 def acc(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dim={'VEC2':2,'VEC3':3,'SCALAR':1}[a['type']];return np.frombuffer(b,dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count']*dim,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,dim)
 st=[];mn=[];mx=[]
 for m in g['meshes']:
  for pr in m['primitives']:
   pts=acc(pr['attributes']['POSITION']);nr=acc(pr['attributes']['NORMAL']);pts,k=np.unique(pts,axis=0,return_inverse=True);f=k[acc(pr['indices']).reshape(-1,3)];edges=f[:,[0,1,1,2,2,0]].reshape(-1,2);ue,ec=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True);du=len(np.unique(edges,axis=0));vol=float((pts[f[:,0]]*np.cross(pts[f[:,1]],pts[f[:,2]])).sum()/6);no=np.linalg.norm(nr,axis=1)
   st.append(dict(triangles=len(f),vertices=len(pts),unpairedEdges=int(sum(ec!=2)),windingConflicts=int(len(edges)-du),zeroNormals=int(sum(no<.7)),signedVolume=round(vol,12)));mn.append(pts.min(0));mx.append(pts.max(0))
 size=np.max(mx,axis=0)-np.min(mn,axis=0);return st,float(size[2]/max(size[:2]))
def analyze(path):
 id=path.name.split('-')[0];ip=Path('evidence')/(id+'-reference.png')
 a=aligned(ip);b=aligned('evidence/'+id+'-unlit.png');ma=a[:,:,3]>a[:,:,3].max()*.5;mb=b[:,:,3]>b[:,:,3].max()*.5;both=ma&mb
 qa=dict(asset=path.name,official_url='https://florr.io/petals/'+str(int(id) if '_' not in id else id)+'.svg',official_sha256=h('sources/'+str(int(id) if '_' not in id else id)+'.svg'),model_sha256=h(path),referenceObjectMaskIoU=round(float(both.sum()/(ma|mb).sum()),5),frontRGBMeanAbsoluteError_255=round(float(np.mean(np.abs(a[:,:,:3].astype(float)-b[:,:,:3].astype(float))[both])),3))
 # Compare classification into distinct official swatches incl outline/motif on eroded support; flat-color item exempt.
 col,cnt=np.unique(a[ma,:3],axis=0,return_counts=True);cols=col[np.argsort(-cnt)];p=[]
 for col in cols:
  if all(np.linalg.norm(col.astype(float)-v)>20 for v in p):p.append(col.astype(float))
  if len(p)>=5:break
 def cl(v):return np.argmin(np.array([np.linalg.norm(v[:,:,:3].astype(float)-s,axis=2) for s in p]),axis=0)
 ca,cb=cl(a),cl(b);m=nd.binary_erosion(both,iterations=2)
 qa['motifPaletteAgreement']=round(float(np.mean(ca[m]==cb[m])),4);st,dr=stats(path);qa['solids']=st;qa['depthToWidth']=round(dr,4);qa['renderEngine']='Three.js r180 GLTFLoader, Chromium WebGL2 SwiftShader, orthographic, 360px';qa['usefulViews']={}
 for n in ('front','quarter','side','back'):
  im=Image.open('evidence/'+id+'-'+n+'.png').convert('RGBA');qa['usefulViews'][n]=im.getbbox()
 digestPath=Path('evidence/'+id+'-render.json');qa['renderMatchesDeliveredGLB']=digestPath.exists() and json.loads(digestPath.read_text())['sha256']==h(path);qa['checks']=[qa['referenceObjectMaskIoU']>.954 and qa['frontRGBMeanAbsoluteError_255']<8 and qa['motifPaletteAgreement']>.93,all(t['unpairedEdges']==0 and t['windingConflicts']==0 and t['zeroNormals']==0 and t['signedVolume']>0 for t in st) and dr>.04,all(qa['usefulViews'].values()) and qa['renderMatchesDeliveredGLB']];return qa
if __name__=='__main__':
 sel=set(sys.argv[1:]);ds=[]
 for path in sorted(Path('models').glob('*.glb')):
  if sel and path.name.split('-')[0] not in sel:continue
  if not Path('evidence/'+path.name.split('-')[0]+'-side.png').is_file():continue
  qa=analyze(path);ds.append(qa);print(path.name,qa['referenceObjectMaskIoU'],qa['frontRGBMeanAbsoluteError_255'],qa['motifPaletteAgreement'],qa['depthToWidth'],qa['checks'],[(k['unpairedEdges'],k['zeroNormals']) for k in qa['solids']])
 Path('report.json').write_text(json.dumps(ds,indent=2))
 for start in range(0,len(ds),8):
  subset=ds[start:start+8];sh=Image.new('RGB',(1008,124*len(subset)+44),'#202834');d=ImageDraw.Draw(sh);ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
  for ix,n in enumerate(['Object artwork','Unlit mesh','Studio front','3/4 view','Thin edge','Reverse']):d.text((ix*163+20,13),n,fill='white',font=ft)
  for j,qa in enumerate(subset):
   id=qa['asset'].split('-')[0];d.text((4,43+j*124),qa['asset'][:-4],fill='#b1cad0',font=ft)
   for ix,n in enumerate(['reference','unlit','front','quarter','side','back']):
    im=Image.open('evidence/'+id+'-'+n+'.png').convert('RGBA');im=im.crop(im.getbbox());im.thumbnail((159,98),Image.Resampling.LANCZOS);sh.paste(im,(ix*163+(163-im.width)//2,64+j*124+(98-im.height)//2),im)
  sh.save('evidence/sheet-'+str(start//8+1)+'.jpg',quality=92)
