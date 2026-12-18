"""Build the soap films of Bubble 013 / Magic Bubble 091. Original authored continuous texture and manifold.
Usage: python bubble_013.py [out.glb] or python bubble_013.py --magic [out.glb]. Dependencies: Python 3, NumPy, Pillow.
Axes: +Z official front, +Y up. No atlas split at the equator, or shell patch.
"""
import sys, io, struct, json, math
from pathlib import Path
import numpy as np
from PIL import Image

def figure(t,a):
    x=np.sin(t)*np.cos(a); y=np.cos(t); z=np.sin(t)*np.sin(a)
    # Just off a perfect sphere as a free, buoyant film; not a flattened icon slab.
    d=1.+.006*(x*y)+.005*(3*y*y-1)*z
    return np.stack((x*d, y*d*1.004, z*d*.995),axis=-1)

def smoothstep(e0,e1,v):
    t=np.clip((v-e0)/(e1-e0),0,1); return t*t*(3-2*t)
def unit(v): return np.array(v)/np.linalg.norm(v)
def glint(n,center,width,height,rotation=0):
    c=unit(center); right=unit(np.cross([0.,1,0],c)); up=np.cross(c,right)
    vx=n@right; vy=n@up; facing=np.clip(n@c,0,1)
    u=(vx*np.cos(rotation)+vy*np.sin(rotation))/width
    v=(-vx*np.sin(rotation)+vy*np.cos(rotation))/height
    return np.exp(-1.8*(u*u+v*v)**1.25)*smoothstep(.32,.65,facing)

def arc(n,axis,offset,width,aim,spread):
    axis=unit(axis); aim=unit(aim-axis*(np.array(aim)@axis)); tangent=unit(np.cross(axis,aim))
    latitude=n@axis; phi=np.arctan2(n@tangent,n@aim)
    path=offset+.075*np.sin(2.4*phi+.25)
    return np.exp(-((latitude-path)/width)**2-(phi/spread)**4)
def texture(w=1024,h=512,magic=False):
    # All painting happens on S^2, not per hemisphere. Sampling lines wrap through the UV seam.
    a=((np.arange(w)+.5)/w*2*np.pi)[None,:]
    t=((np.arange(h)+.5)/h*np.pi)[:,None]
    x=np.sin(t)*np.cos(a); y=np.broadcast_to(np.cos(t),(h,w)); z=np.sin(t)*np.sin(a)
    n=np.stack((x,y,z),axis=-1)
    # Soft, elongated studio reflections on a continuous spherical surface. Primary matches the
    # upper-right white glint of the official front; the rear has its own curved return reflection.
    p=glint(n,[.32,.34,.89],.195,.145,.49)**.83
    p2=glint(n,[.57,.47,.67],.060,.035,-.05)
    broad=glint(n,[-.68,.30,.69],.36,.075,-.88)
    rear=glint(n,[-.35,.49,-.80],.29,.095,-.45)
    small=glint(n,[.32,-.43,-.84],.18,.058,.62)
    horizon=.17*x-.14*y+.975*z
    # Broad edge roll-off. Variable phase and strength break a ruler-straight painted equator.
    edge=np.exp(-(np.abs(horizon)/.30)**2)
    lobes=.54+.20*y-.18*x+.12*np.sin(3*y+2*x)
    flow=(2.45*y+1.6*x-.52*z +.33*np.sin(3*x-2*z)+.3*x*y)
    phase=flow*1.25
    # Desaturated interference hues (cool cyan, pink, amber), never a metallic rainbow toy.
    rgb=np.stack([.84+.105*np.cos(phase+.3),
                  .92+.068*np.cos(phase-1.58),
                  .945+.052*np.cos(phase-3.5)],-1)
    # Curved, tapered caustics (not round painted decals). Their position and width
    # follow a continuous 3-D path; no painted meridian at the front/back join.
    ca=arc(n,[.10,.06,1.],.34,.067,[-.65,.76,.2],.65)
    cb=arc(n,[.08,-.22,1.],.21,.105,[.67,-.72,.36],.65)
    cc=arc(n,[-.87,.18,-.43],-.02,.088,[-.08,.84,-.54],.64)
    cd=arc(n,[.69,-.08,-.72],.21,.075,[-.51,-.56,-.64],.65)
    lustre=arc(n,[.10,.06,1.],.46,.045,[-.68,.72,.2],.52)
    spread=np.clip(edge*lobes*.36+.88*cb+.42*cc+.55*cd,0,.81)
    hue=np.stack([.46+.32*np.cos(phase+.75),
                  .67+.20*np.cos(phase-1.58),.84+.11*np.cos(phase-3.5)],-1)
    rgb=rgb*(1-spread[...,None])+hue*spread[...,None]
    white=np.clip(.88*p+.64*p2+.62*rear+.38*broad+.28*small+.85*ca+.33*cc+.37*lustre,0,1)
    rgb=rgb*(1-white[...,None])+np.array([1.,.997,.983])*white[...,None]
    alpha=.132+.035*y*y+.36*edge*lobes+.10*broad+.64*p+.39*p2+.43*rear+.16*small+.50*ca+.32*cb+.39*cc+.31*cd+.17*lustre
    if magic:
        # The official magic variant differs in pigment, not in the source circle or glint position.
        # Work in straight-alpha sRGB; bright aqua edge and turquoise body survive on white grounds.
        rgb=np.clip(rgb*np.array([.37,.94,.98])+np.array([.36,.05,.02])*white[...,None],0,1)
        alpha=np.clip(alpha*1.05+.065,0,.88)
    return Image.fromarray(np.rint(np.clip(np.dstack((rgb,alpha)),0,1)*255).astype('uint8'),'RGBA')

def build(path,ns=128,nt=80,magic=False):
    v=[]; uv=[]; normals=[]; faces=[]
    for j in range(nt+1):
        t=np.pi*j/nt
        for i in range(ns+1):
            a=2*np.pi*i/ns
            v.append(figure(t,a));uv.append((i/ns,j/nt))
            if j in (0,nt): n=np.array([0.,1 if j==0 else -1,0.])
            else:
                p=figure(t+1e-5,a)-figure(t-1e-5,a); q=figure(t,a+1e-5)-figure(t,a-1e-5)
                n=unit(np.cross(q,p)) 
            normals.append(n)
            if i!=ns and j!=nt:
                k=j*(ns+1)+i
                if j!=0: faces.append((k,k+1,k+ns+1))
                if j!=nt-1: faces.append((k+1,k+ns+2,k+ns+1))
    # Keep normals and winding outward in both variants.
    v=np.array(v,'<f4')*(.5 if magic else 1.); normals=np.array(normals,'<f4'); f=np.array(faces,'<u2')
    if np.sum(v*normals)<0:normals*=-1
    if np.mean(np.sum(v[f[:,0]]*np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1))<0:f=f[:,::-1].copy()
    z=bytearray(); views=[]; access=[]
    def store(content,target=None):
        z.extend(b'\0'*(-len(z)%4)); views.append(dict(buffer=0,byteOffset=len(z),byteLength=len(content)))
        if target:views[-1]['target']=target
        z.extend(content);return len(views)-1
    def acc(arr,component,type_,target,position=False):
        a=dict(bufferView=store(arr.tobytes(),target),componentType=component,count=len(arr),type=type_)
        if position:a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        access.append(a);return len(access)-1
    pos=acc(v,5126,'VEC3',34962,True); nor=acc(normals,5126,'VEC3',34962); uv=acc(np.array(uv,'<f4'),5126,'VEC2',34962); idx=acc(f.flatten(),5123,'SCALAR',34963)
    im=io.BytesIO();texture(magic=magic).save(im,format='PNG',compress_level=9);iv=store(im.getvalue())
    extensions={'KHR_materials_ior':{'ior':1.333},'KHR_materials_iridescence':{'iridescenceFactor':.38,'iridescenceIor':1.33,'iridescenceThicknessMinimum':285,'iridescenceThicknessMaximum':395},'KHR_materials_specular':{'specularFactor':.9}}
    m=dict(name='Soap film / continuous thin interference layer',alphaMode='BLEND',doubleSided=False,
        pbrMetallicRoughness={'baseColorTexture':{'index':0},'roughnessFactor':.21,'metallicFactor':0},extensions=extensions)
    name=('Magic Bubble' if magic else 'Bubble')+' / closed soap film'
    gl=dict(asset={'version':'2.0','generator':'2n bubble_013.py r2'},extensionsUsed=list(extensions),scene=0,scenes=[{'nodes':[0]}],nodes=[{'name':name,'mesh':0}],
        meshes=[{'name':name,'primitives':[{'attributes':{'POSITION':pos,'NORMAL':nor,'TEXCOORD_0':uv},'indices':idx,'material':0}]}],materials=[m],
        samplers=[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':33071}],textures=[{'sampler':0,'source':0}],images=[{'bufferView':iv,'mimeType':'image/png'}],
        accessors=access,bufferViews=views,buffers=[{'byteLength':len(z)}])
    js=json.dumps(gl,separators=(',',':'),ensure_ascii=True).encode();js+=b' '*(-len(js)%4);z+=b'\0'*(-len(z)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(z),len(js),b'JSON')+js+struct.pack('<I4s',len(z),b'BIN\0')+z)
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--magic',action='store_true',help='use the cyan 091 variant and its original unit diameter')
    parser.add_argument('output',nargs='?',type=Path)
    args=parser.parse_args()
    dest=args.output or Path(__file__).resolve().parents[2]/'models'/('091-magic-bubble.glb' if args.magic else '013-bubble.glb')
    build(dest,magic=args.magic)
