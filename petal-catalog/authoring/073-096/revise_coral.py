"""#90: continuous, pore-free Coral. Python 3.12, Pillow, numpy, scipy, VTK 9.3, sibling ras.py.
Usage: python revise_coral.py /path/to/90.svg /path/to/090-coral.glb
The only incorporated reference is the SHA-checked original front. The reverse and thickness
are authored; official SVG source is neither bundled nor fetched by this script.
"""
import hashlib,io,json,struct,sys
from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from PIL import Image
from vtkmodules.vtkCommonCore import VTK_FLOAT
from vtkmodules.vtkCommonDataModel import vtkImageData
from vtkmodules.vtkFiltersCore import vtkFlyingEdges3D, vtkDecimatePro, vtkWindowedSincPolyDataFilter, vtkPolyDataNormals
from vtkmodules.util.numpy_support import numpy_to_vtk,vtk_to_numpy
from ras import raster

PIN='1edaae17ba9dd8beaf424a9fd15f68ac3166674bf5ea8bb5a91fe4249abf7e23'
def make(src,out):
    raw=Path(src).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PIN:raise ValueError('Not the pinned official Coral #90 face')
    root=ET.fromstring(raw)
    assert len(root)==4 and root[-2].get('stroke')=='#000' and root[-1].get('fill')=='#fff'
    for e in list(root)[-2:]:root.remove(e)
    # Crop square reference pixels, retain full branch-to-branch negative space.
    a=np.asarray(raster(ET.tostring(root),896))
    yy,xx=np.where(a[:,:,3]>=128);pad=10
    pix=a[yy.min()-pad:yy.max()+pad+1,xx.min()-pad:xx.max()+pad+1]
    hp,wp=pix.shape[:2];sp=max(np.ptp(yy)+1,np.ptp(xx)+1)
    inside=pix[:,:,3]>=128
    # This fill only affects an *enclosed* island. Open spaces between branches never close.
    inside=ndi.binary_fill_holes(inside)
    tex=pix.copy();valid=pix[:,:,3]>=225
    _,near=ndi.distance_transform_edt(~valid,return_indices=True)
    tex=tex[near[0],near[1],:3] # opaque RGB: no alpha holes, occlusion maps or baked dots
    # Reverse carries a clean satin lilac; shoulder fades to the same edge pigment as
    # the front. The colour on either UV island is identical next to the seam.
    yytex,xxtex=np.indices(inside.shape)
    dep=ndi.distance_transform_edt(inside)/sp
    blend=np.clip((dep-.012)/.092,0,1);blend=(blend*blend*(3-2*blend))[:,:,None]
    pigment=np.array([165.,141.,205.])[None,None,:]*(1+.022*(yytex/hp-.5)+.016*(xxtex/wp-.5))[:,:,None]
    reverse=np.uint8(np.clip(tex*(1-blend)+pigment*blend,0,255))
    size=(384,round(384*hp/wp))
    front=Image.fromarray(tex).resize(size,Image.Resampling.LANCZOS)
    back=Image.fromarray(reverse).resize(size,Image.Resampling.LANCZOS)
    im=Image.new('RGB',(size[0],2*size[1]));im.paste(front,(0,0));im.paste(back,(0,size[1]))
    png=io.BytesIO();im.save(png,format='PNG',compress_level=9)
    side=300;w=round(wp*side/sp);h=round(hp*side/sp)
    area=Image.fromarray((inside*255).astype('uint8')).resize((w,h),Image.Resampling.LANCZOS)
    m=np.asarray(area)[::-1]>=128
    # Dirichlet solution -laplacian u = 2. Unlike distance-to-outline inflation this has
    # no medial-axis crease at the Y junction. A single implicit surface blends the arms
    # into the trunk; neither patch discs nor intersecting pill shapes are introduced.
    h,w=m.shape; yy,xx=np.where(m); ids=np.full(m.shape,-1,dtype=int);n=len(xx);ids[yy,xx]=np.arange(n)
    row=[np.arange(n)];col=[np.arange(n)];dat=[np.full(n,4.)]
    for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
        ix=ids[yy+dy,xx+dx];valid=ix>=0;row.append(np.flatnonzero(valid));col.append(ix[valid]);dat.append(-np.ones(np.count_nonzero(valid)))
    A=coo_matrix((np.concatenate(dat),(np.concatenate(row),np.concatenate(col))),shape=(n,n)).tocsr()
    field=np.zeros(m.shape,float);field[m]=spsolve(A,np.full(n,2.))
    # Give the implicit sheet a normal continuation just outside the SVG boundary.
    outdist,near=ndi.distance_transform_edt(~m,return_indices=True)
    field[~m]=-field[near[0],near[1]][~m]*outdist[~m]
    field=ndi.gaussian_filter(field,1.4)
    field*=.146**2/field.max()
    spacing=1/side
    Y,X=np.indices((h,w));X=(X-(w-1)/2)*spacing;Y=(Y-(h-1)/2)*spacing
    bend=.050*(2*X)**2+.050*(2*X)*(2*Y)-.018
    z0=-.23;nz=round(.48/spacing)+1
    Z=z0+np.arange(nz)*spacing
    vox=np.float32(field[None]-(Z[:,None,None]-bend[None])**2)
    img=vtkImageData();img.SetDimensions(w,h,nz);img.SetSpacing(spacing,spacing,spacing);img.SetOrigin(X.min(),Y.min(),z0)
    img.GetPointData().SetScalars(numpy_to_vtk(vox.ravel(),deep=True,array_type=VTK_FLOAT))
    mc=vtkFlyingEdges3D();mc.SetInputData(img);mc.SetValue(0,0.0);mc.ComputeGradientsOff();mc.ComputeNormalsOff();mc.Update()
    smooth=vtkWindowedSincPolyDataFilter();smooth.SetInputConnection(mc.GetOutputPort());smooth.SetNumberOfIterations(28);smooth.SetPassBand(.11);smooth.FeatureEdgeSmoothingOff();smooth.BoundarySmoothingOff();smooth.NormalizeCoordinatesOn();smooth.Update()
    dec=vtkDecimatePro();dec.SetInputConnection(smooth.GetOutputPort());dec.PreserveTopologyOn();dec.SplittingOff();dec.BoundaryVertexDeletionOff()
    dec.SetTargetReduction(max(0.,1-12000/smooth.GetOutput().GetNumberOfCells()));dec.Update()
    no=vtkPolyDataNormals();no.SetInputConnection(dec.GetOutputPort());no.ComputePointNormalsOn();no.ComputeCellNormalsOff();no.SplittingOff();no.ConsistencyOn();no.AutoOrientNormalsOn();no.Update()
    pd=no.GetOutput();p=vtk_to_numpy(pd.GetPoints().GetData()).astype('<f4');norm=vtk_to_numpy(pd.GetPointData().GetNormals()).astype('<f4')
    face=vtk_to_numpy(pd.GetPolys().GetConnectivityArray()).reshape(-1,3).astype('<u2')
    assert p.shape[0]<65535 and np.isfinite(p).all() and np.isfinite(norm).all()
    # Use one opaque material and two joined UV charts. Duplicate only seam attributes, never geometric shells.
    uv=np.column_stack((p[:,0]*sp/wp+.5,.5-p[:,1]*sp/hp)).astype('<f4')
    equator=.050*(2*p[:,0])**2+.050*(2*p[:,0])*(2*p[:,1])-.018
    rear=(p[:,2]-equator)[face].mean(axis=1)<0
    remap=face.astype('uint32')+rear[:,None].astype('uint32')*len(p)
    used,idxmap=np.unique(remap,return_inverse=True);face=idxmap.reshape(-1,3).astype('<u2')
    base=used%len(p);isback=used>=len(p);p=p[base];norm=norm[base];uv=uv[base]
    uv[:,1]=(uv[:,1]+isback.astype('f4'))*.5
    attrs={}; acc=[];views=[];binary=bytearray()
    def append(raw,target=None):
        binary.extend(b'\0'*(-len(binary)%4));v={'buffer':0,'byteOffset':len(binary),'byteLength':len(raw)}
        if target:v['target']=target
        views.append(v);binary.extend(raw);return len(views)-1
    def vec(arr,kind,typ,target):
        i=append(arr.tobytes(),target);acc.append({'bufferView':i,'componentType':typ,'count':len(arr),'type':kind,'min':arr.min(0).reshape(-1).tolist(),'max':arr.max(0).reshape(-1).tolist()});return len(acc)-1
    for name,x,kind in [('POSITION',p,'VEC3'),('NORMAL',norm,'VEC3'),('TEXCOORD_0',uv,'VEC2')]:attrs[name]=vec(x,kind,5126,34962)
    idx=vec(face.ravel(),'SCALAR',5123,34963);pngView=append(png.getvalue())
    meta={'id':90,'slug':'coral','source':'https://florr.io/petals/90.svg','source_sha256':PIN,'front':'+Z','up':'+Y','official_scope':'2D front only; depth and reverse are authored','creator_spec':'Single opaque closed pore-free lilac Y branch. Original exterior branch gaps preserved. Poisson-blended junction/thickness, no overlaid cap pieces.'}
    mat={'name':'Satin lilac, pore-free','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'roughnessFactor':.67,'metallicFactor':0},'alphaMode':'OPAQUE','doubleSided':False}
    j={'asset':{'version':'2.0','generator':'Florr #90 continuous coral volume'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Coral'}],'meshes':[{'name':'Continuous three-armed coral','primitives':[{'attributes':attrs,'indices':idx,'material':0}]}],'accessors':acc,'bufferViews':views,'buffers':[{'byteLength':len(binary)}],'images':[{'bufferView':pngView,'mimeType':'image/png'}],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],'textures':[{'source':0,'sampler':0}],'materials':[mat],'extras':meta}
    js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4);binary.extend(b'\0'*(-len(binary)%4))
    b=struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(binary),len(js),0x4e4f534a)+js+struct.pack('<II',len(binary),0x004e4942)+binary
    Path(out).write_bytes(b)
if __name__=='__main__':make(*sys.argv[1:])
