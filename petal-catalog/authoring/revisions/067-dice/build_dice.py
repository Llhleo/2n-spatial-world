#!/usr/bin/env python3
"""Rebuild #067 Dice as an indexed, closed, six-sided solid; scipy and numpy only.
Usage: python3 build_dice.py path/to/models/067-dice.glb
+Z is the five; the unrotated asset is a true cube. Use preferredCameraUp when
matching the official 2D illustration's roll. No official art is embedded."""
import sys, json, math, itertools, struct
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay
T=.870  # icon's 2.14-unit outline radius on a 16.43-unit half edge
B=.739  # boundary of the white enamel inset; remaining band is pale grey
S=.72   # world half edge; counts and surface measurements below normalized
E=8; N=40
POL={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],
     4:[(-1,-1),(-1,1),(1,-1),(1,1)],
     5:[(-1,-1),(-1,1),(0,0),(1,-1),(1,1)],
     6:[(x,y) for x in (-1,1) for y in (-1,0,1)]}
# x,y,z labels are authored with conventional opposite faces totaling seven.
FRAMES=[(5,[1,0,0],[0,1,0],[0,0,1]),(2,[-1,0,0],[0,1,0],[0,0,-1]),
 (1,[0,0,-1],[0,1,0],[1,0,0]),(6,[0,0,1],[0,1,0],[-1,0,0]),
 (4,[1,0,0],[0,0,-1],[0,1,0]),(3,[1,0,0],[0,0,1],[0,-1,0])]
def norm(v):
    v=np.array(v,float);return v/np.linalg.norm(v)
def srgb(c):
    x=c/255;return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
MATS=[('White ceramic face',255,.52),('Dove-grey rounded edge',207,.58),('Inset graphite pips',119,.68)]
def main(dst):
    verts=[]; normals=[]; used={};groups=[[] for _ in MATS]; buf=bytearray();views=[]; acc=[]
    def idx(p,n):
        key=tuple(np.round(np.concatenate((p,n)),8))
        if key not in used:
            used[key]=len(verts);verts.append(np.array(p)*S);normals.append(n)
        return used[key]
    def face(a,b,c,mat):
        cr=np.cross(verts[b]-verts[a],verts[c]-verts[a])
        if np.linalg.norm(cr)<1e-12:raise ValueError('degenerate')
        if np.dot(cr,normals[a]+normals[b]+normals[c])<0:b,c=c,b
        groups[mat].extend((a,b,c))
    def quad(a,b,c,d,mat):
        face(a,b,c,mat);face(a,c,d,mat)
    sq=lambda e:[(-e,-e),(e,-e),(e,e),(-e,e)]
    for count,h,v,fn in FRAMES:
        h,v,fn=map(np.array,(h,v,fn))
        place=lambda x,y,z,normal:idx(x*h+y*v+z*fn,normal)
        ip=[place(x,y,1,fn) for x,y in sq(B)];op=[place(x,y,1,fn) for x,y in sq(T)]
        for j in range(4):
            k=(j+1)%4;quad(ip[j],op[j],op[k],ip[k],1)
        # Original face has four corner dots at 0.348 of half side, graphite r=0.191.
        # Other faces space their rows to keep the repeated pips disjoint.
        dc,rad=(.348,.191) if count==5 else (.45,.145)
        points=sq(B);ids=ip.copy();owners=[-1]*4
        for q,(gx,gy) in enumerate(POL[count]):
            cx,cy=gx*dc,gy*dc;depth=.046
            previous=None
            for ratio in (1,.84,.63,.42,.21):
                ring=[]
                for i in range(N):
                    th=math.tau*i/N;cs,sn=math.cos(th),math.sin(th)
                    x,y=cx+rad*ratio*cs,cy+rad*ratio*sn
                    slope=(4*depth/rad)*ratio*(1-ratio**2)
                    n=norm(fn-slope*(cs*h+sn*v))
                    vert=place(x,y,1-depth*(1-ratio**2)**2,n);ring.append(vert)
                    if previous is None:points.append((x,y));ids.append(vert);owners.append(q)
                if previous is not None:
                    for j in range(N):k=(j+1)%N;quad(previous[j],previous[k],ring[k],ring[j],2)
                previous=ring
            c=place(cx,cy,1-depth,fn)
            for j in range(N):face(previous[j],previous[(j+1)%N],c,2)
        # The mouth rings are empty disjoint Delaunay circles. Remove only their
        # interior triangulations: the carved pip bowls share those same vertices.
        for a,b,c in Delaunay(points).simplices:
            if owners[a]>=0 and owners[a]==owners[b]==owners[c]:continue
            face(ids[a],ids[b],ids[c],0)
    # Twelve quarter-circle edges, each tangent to two truly planar faces.
    for axis in range(3):
        i,j=[n for n in range(3) if n!=axis]
        for si,sj in itertools.product((-1,1),repeat=2):
            old=None
            for k in range(E+1):
                n=np.zeros(3);n[i]=si*(E-k);n[j]=sj*k;n=norm(n);pair=[]
                for a in (-T,T):
                    b=np.zeros(3);b[axis]=a;b[i]=si*T;b[j]=sj*T
                    pair.append(idx(b+(1-T)*n,n))
                if old:quad(*old,*reversed(pair),1)
                old=pair
    # Eight spherical octants. Normalized barycentric edge samples exactly
    # coincide with the cylinders; there are no intersecting corner pieces.
    for sign in itertools.product((-1,1),repeat=3):
        sign=np.array(sign);grid={}
        for i in range(E+1):
            for j in range(E+1-i):
                n=norm(np.array([i,j,E-i-j])*sign)
                grid[i,j]=idx(T*sign+(1-T)*n,n)
        for i in range(E):
            for j in range(E-i):
                face(grid[i,j],grid[i+1,j],grid[i,j+1],1)
                if i+j<E-1:face(grid[i+1,j],grid[i+1,j+1],grid[i,j+1],1)
    def accessor(arr,dt,comp,kind,target):
        arr=np.ascontiguousarray(arr,dtype=dt);offset=len(buf);bs=arr.tobytes();buf.extend(bs);buf.extend(b'\0'*(-len(buf)%4))
        views.append(dict(buffer=0,byteOffset=offset,byteLength=len(bs),target=target))
        a=dict(bufferView=len(views)-1,componentType=comp,count=len(arr),type=kind)
        if not acc:a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        acc.append(a);return len(acc)-1
    pos=accessor(verts,'<f4',5126,'VEC3',34962);nor=accessor(normals,'<f4',5126,'VEC3',34962)
    prim=[dict(attributes=dict(POSITION=pos,NORMAL=nor),indices=accessor(g,'<u2',5123,'SCALAR',34963),material=i) for i,g in enumerate(groups)]
    materials=[dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=[srgb(color)]*3+[1.0],metallicFactor=0,roughnessFactor=rough)) for name,color,rough in MATS]
    theta=math.atan2(17.76,22.38);up=[math.sin(theta),math.cos(theta),0.]
    obj=dict(asset=dict(version='2.0',generator='Florr catalog procedural ceramic dice 2'),scene=0,scenes=[dict(nodes=[0])],
      nodes=[dict(name='Dice',mesh=0)],meshes=[dict(name='067 Dice',primitives=prim,extras=dict(front=[0,0,1],preferredCameraUp=up,faceValues={'+Z':5,'-Z':2,'+X':1,'-X':6,'+Y':4,'-Y':3}))],
      materials=materials,buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=acc)
    data=json.dumps(obj,separators=(',',':')).encode();data+=b' '*(-len(data)%4)
    dst.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(data)+len(buf))+struct.pack('<I4s',len(data),b'JSON')+data+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
if __name__=='__main__':main(Path(sys.argv[1]))

