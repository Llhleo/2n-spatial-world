"""Parametric model authoring: Rock, Glass and Pearl, based on the game's icon forms.
Usage: python scripts/petal-rebuild/minerals.py --root .  (Python 3, numpy, Pillow)
Closed volumes in metres, one material and primitive each; no external textures/codecs.
Coordinates in outline recipes correspond to Florr's 110-unit icon viewbox, sans labels.
"""
from pathlib import Path
from io import BytesIO
import argparse,json,struct
import numpy as np
from PIL import Image,ImageDraw

RECIPES={
 'rock':dict(id=3,folder='garden-petals',feature=1,span=.1502,
             points=[(72.340,47.857),(60.488,65.540),(38.840,59.167),(38.626,36.662),(61.482,28.012)],
             corner=2.143,inside=.798,depth=.33),
 'glass':dict(id=79,folder='garden-petals',feature=2,span=.1004,
              points=[(65.034,63.484),(41.670,58.586),(46.519,46.130),(56.069,29.316),(67.999,45.273)],
              corner=3.572,inside=.793,depth=.198),
 'pearl':dict(id=32,folder='ocean-petals',feature=-2,span=.3001)
}

def png(im):
    buf=BytesIO();im.save(buf,format='PNG',compress_level=9);return buf.getvalue()

def glb(name,points,normals,uv,faces,texture,rough,transparent=False):
    positions=np.array(points,dtype='<f4');normals=np.asarray(normals,dtype='<f4');uv=np.asarray(uv,dtype='<f4')
    faces=np.array(faces,dtype='<u2').ravel()
    jb=[];chunks=[];cursor=0
    for i,ch in enumerate([positions.tobytes(),normals.tobytes(),uv.tobytes(),faces.tobytes(),png(texture)]):
        v={'buffer':0,'byteOffset':cursor,'byteLength':len(ch)}
        if i<4:v['target']=34963 if i==3 else 34962
        jb.append(v);ch+=b'\0'*(-len(ch)%4);chunks.append(ch);cursor+=len(ch)
    access=[{'bufferView':i,'componentType':5123 if i==3 else 5126,'count':len(x),'type':t} for i,(x,t) in enumerate(zip([positions,normals,uv,faces],['VEC3','VEC3','VEC2','SCALAR']))]
    access[0].update(min=positions.min(0).tolist(),max=positions.max(0).tolist())
    mat={'name':name+' • enamel' if name=='pearl' else name,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0.,'roughnessFactor':rough}}
    if transparent:mat.update(alphaMode='BLEND',doubleSided=False)
    j={'asset':{'version':'2.0','generator':'2n parametric mineral studio'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':name,'mesh':0}],
       'meshes':[{'name':name,'primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},'indices':3,'material':0}]}],
       'buffers':[{'byteLength':cursor}],'bufferViews':jb,'accessors':access,'materials':[mat],
       'images':[{'bufferView':4,'mimeType':'image/png'}],'samplers':[{'wrapS':33071,'wrapT':33071,'magFilter':9729,'minFilter':9987}],
       'textures':[{'source':0,'sampler':0}]}
    doc=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode('utf-8');doc+=b' '*(-len(doc)%4);b=b''.join(chunks)
    return struct.pack('<III',0x46546c67,2,28+len(doc)+len(b))+struct.pack('<I4s',len(doc),b'JSON')+doc+struct.pack('<I4s',len(b),b'BIN\0')+b

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-30)

def axis(points,feature):
    x,y,z=np.asarray(points).T
    if feature==1: return np.stack([x,z,-y],axis=1)   # garden rock upper surface, XZ plane
    if feature==-2:return np.stack([-x,y,-z],axis=1)  # companion's existing -Z front
    return np.stack([x,y,z],axis=1)                    # Garden glass, XY plane

def outer_profile(points,radius,samples=8):
    # Offset the five defining faces; radius describes a genuinely rounded outline,
    # not a low-poly corner with an ink contour printed onto unused square geometry.
    rows=[]
    for i,o in enumerate(points):
        before=unit(o-points[i-1]);after=unit(points[(i+1)%len(points)]-o)
        a,b=(np.arctan2(v[1],v[0])-np.pi/2 for v in (before,after))
        b=a+(b-a)%(2*np.pi)
        for t in np.linspace(a,b,samples): rows.append(o+radius*np.array([np.cos(t),np.sin(t)]))
    return np.array(rows)

def shard(name,cfg):
    p=np.array(cfg['points']);p[:,1]*=-1; area=np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))
    if area<0:p=p[::-1]
    hull=outer_profile(p,cfg['corner'])
    ctr=(hull.max(0)+hull.min(0))/2;span=np.ptp(hull,axis=0).max()
    hull=(hull-ctr)/span;p=(p-ctr)/span;depth=cfg['depth'];rock=name=='rock'
    # Separate convex top facet, rounded chamfer, girdle, weighty offset bottom.
    # Preserve the icon outline on the outermost ring; bevels get their own slopes.
    layers=[(.62,-.52),(.82,-.46),(.96,-.28),(1.,-.10),(1.,.04),(.992,.14),(.965,.23),(.91,.33),(.805,.405),(.66,.45)]
    if not rock:layers=[(.68,-.51),(.89,-.42),(.985,-.23),(1.,-.11),(1.,.06),(.99,.15),(.96,.22),(.89,.32),(.79,.40),(.64,.44)]
    n=len(hull); vertices=[]; faces=[]
    for scale,height in layers:
        # Asymmetry in depth, not a symmetry-breaking change to the silhouette.
        q=hull*scale + (np.array([-.08,.045]) if rock else np.array([.045,-.025]))*(1-scale)
        lift=height*depth+(q[:,0]*(.057 if rock else .087)+q[:,1]*(.044 if rock else -.030))*min(1,(abs(height)+.15)*2)
        vertices.extend(np.c_[q,lift])
    for j in range(len(layers)-1):
        for k in range(n):
            a=j*n+k;b=j*n+(k+1)%n;faces.extend([(a,b,b+n),(a,b+n,a+n)])
    bottom=len(vertices);vertices.append((-.03,.02,-depth*.545))
    top=len(vertices);vertices.append((-.035,.065,depth*.46))
    for i in range(n):
        faces.append((bottom,(i+1)%n,i));j=(len(layers)-1)*n;faces.append((top,j+i,j+(i+1)%n))
    v=np.array(vertices);f=np.array(faces);normal=np.zeros_like(v)
    for i,j,k in faces:
        tri=unit(np.cross(v[j]-v[i],v[k]-v[i]))
        for a,b,c in ((i,j,k),(j,k,i),(k,i,j)):
            angle=np.arccos(np.clip(unit(v[b]-v[a])@unit(v[c]-v[a]),-1,1));normal[a]+=angle*tri
    # Analytic ink distance for Rock; Glass is transparent white with a 69.8%
    # opaline polished edge surrounding its ~48.6% clear interior.
    N=512
    yy,xx=np.mgrid[:N,:N]; x=((xx+.5)/N-.5)*1.04; y=(.5-(yy+.5)/N)*1.04
    dist=np.full_like(x,10.)
    for a,b in zip(p,np.roll(p,-1,axis=0)):
        dx,dy=(b-a);dist=np.minimum(dist,((x-a[0])*dy*-1+(y-a[1])*dx)/np.hypot(dx,dy))
    if rock:
        ink=np.clip((dist-cfg['corner']/span)*N+.5,0,1)
        # The icon's plain grey face is the motif. Do not add invented cracks or gems.
        val=96+23*ink+2*x+2*y;rgba=np.uint8(np.clip(np.dstack([val,val,val]),0,255))
    else:
        inner=np.clip(dist*N+.5,0,1)
        # Subtle edge tint only; no invented blue point/stripe.
        alpha=(.698*(1-inner)+.486*inner)*255
        rgba=np.uint8(np.dstack([249+5*inner,252+2*inner,255+0*inner,alpha]))
    tex=Image.fromarray(rgba)
    uv=np.c_[v[:,0]/1.04+.5,.5-v[:,1]/1.04]
    return glb(name,axis(v*cfg['span'],cfg['feature']),axis(unit(normal),cfg['feature']),uv,f,tex,.77 if rock else .21,not rock)

def pearl(cfg,close):
    seg,steps=(100,64) if close else (42,26)
    # Continuously curved, slightly oblate nacre with no faceted girdle; the
    # cream ring and single upper-right glint are measured against icon 32.
    r=cfg['span']/2;rz=r*.78;v=[];normals=[];uv=[];faces=[]
    for b in range(steps+1):
        lat=np.pi/2-b*np.pi/steps;rho=np.cos(lat)
        for a in range(seg+1):
            lon=(a/seg-.5)*2*np.pi
            vec=np.array([rho*np.sin(lon),np.sin(lat),rho*np.cos(lon)])
            v.append(vec*[r,r,rz]);normals.append(unit(vec/[r,r,rz]));uv.append((a/seg,b/steps))
    for b in range(steps):
        for a in range(seg):
            i=b*(seg+1)+a;j=i+seg+1
            if b!=0:faces.append((i,j,i+1))
            if b!=steps-1:faces.append((i+1,j,j+1))
    N=1024 if close else 512
    yy,xx=np.mgrid[:N,:N];lat=np.pi/2-(yy+.5)/N*np.pi;lon=((xx+.5)/N-.5)*2*np.pi
    x=np.cos(lat)*np.sin(lon);y=np.sin(lat);z=np.cos(lat)*np.cos(lon)
    t=np.clip((np.abs(z)-.558)/.035,0,1);t=t*t*(3-2*t)
    # Face center: original #fffcd1, rim: original #cfcca9. A small, continuous
    # tone change over the rim prevents an abrupt paint jump on the rear.
    rim=np.array([207,204,169]);inside=np.array([255,252,209])
    color=rim+(inside-rim)*t[...,None]+(2.4*(y+.24*x)-4*(1-np.abs(z)))[...,None]
    spec=np.clip((.229-np.hypot(x-.28572,y-.28572))*N/1.1+.5,0,1)*(z>0)
    color=color*(1-spec[...,None])+255*spec[...,None]
    tex=Image.fromarray(np.uint8(np.round(np.clip(color,0,255))))
    return glb('pearl',axis(v,-2),axis(normals,-2),uv,faces,tex,.34)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=Path('.'));root=parser.parse_args().root/'public/assets'
    for name,c in RECIPES.items():
        paths=[(c['folder'],False)]+([('companion-display',True)] if name=='pearl' else [])
        for folder,close in paths:
            p=root/folder/(name+'.glb');p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(pearl(c,close) if name=='pearl' else shard(name,c));print(p,p.stat().st_size)
if __name__=='__main__':main()
