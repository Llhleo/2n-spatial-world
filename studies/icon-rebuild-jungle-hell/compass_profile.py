"""Two-sided Compass from item 71_6: same outside reading on each face.
The pin, four needle facets, recessed dial and turned case have one continuous
exterior. There are no buried caps, touching solids or coincident faces.
The undetailed half of the old case is replaced without changing its bounds.
"""
import numpy as np
from PIL import Image


def compass(orig, cent, display):
    count = 144 if display else 48
    size = 1024 if display else 512
    palette = ['#bdc3c7', '#3498db', '#e74c3c', '#ecf0f1', '#a7afb4', '#7b878e']
    atlas = Image.new('RGB', (size, size))
    for i, colour in enumerate(palette):
        atlas.paste(colour, (i*size//len(palette), 0, (i+1)*size//len(palette), size))
    # Four authored corners plus their reflections align the case equator after
    # rotating the opposite face 180 degrees about Y. Never mirror a texture.
    tip = np.array([(63.49-55)/20, (47.857-34.634)/20])
    angle = np.arctan2(tip[1], tip[0])
    angles = np.sort(np.r_[np.arange(count)*2*np.pi/count,
                          (angle + np.arange(4)*np.pi/2) % (2*np.pi),
                          (-angle + np.arange(4)*np.pi/2) % (2*np.pi)])
    u = np.round(np.column_stack((np.cos(angles), np.sin(angles))), 13)
    u[u==0] = 0.
    unit = tip/np.linalg.norm(tip)
    perp = np.array([-unit[1], unit[0]])
    # Shorten tip by <0.4% to leave a real sliver of dial inside the lip.
    X, Y = (u@unit)/.783, (u@perp)/.284
    edge = 1./(abs(X)+abs(Y))
    edge_z = .142*(abs(X)*edge) + .154*(abs(Y)*edge)
    def height_at(r):
        return .215 + (edge_z-.215)*r/edge
    def circle(r,z):
        return np.column_stack([u*r, np.broadcast_to(z, len(u))])
    def poly(r,z):
        return np.column_stack([u*r[:,None], np.broadcast_to(z,len(u))])
    def normalize(a):
        return a/np.linalg.norm(a,axis=-1,keepdims=True)
    verts, norms, uv, faces, vid = [], [], [], [], {}
    def vertex(pt,n,k):
        key = (*np.round(pt,13),*np.round(n,12),int(k))
        if key not in vid:
            vid[key]=len(verts); verts.append(key[:3]); norms.append(key[3:6])
            uv.append(((int(k)+.5)/len(palette),.5))
        return vid[key]
    def tri(points,k,ns=None):
        if ns is None: ns = [normalize(np.cross(points[1]-points[0],points[2]-points[0]))]*3
        faces.append([vertex(p,n,k) for p,n in zip(points,ns)])
    def bridge(a,b,k,na=None,nb=None,disk=False):
        # Increasing radius on the +Z face has CCW winding. The reverse face
        # is a proper 3-D rotation and keeps the same winding.
        for i in range(len(u)):
            j=(i+1)%len(u); col=k if np.isscalar(k) else k[i]
            tri([a[i],b[i],b[j]],col,None if na is None else [na[i],nb[i],nb[j]])
            if not disk:
                tri([a[i],b[j],a[j]],col,None if na is None else [na[i],nb[j],na[j]])
    def turned(rows):
        pts=np.array([row[:2] for row in rows]); t=normalize(np.diff(pts,axis=0))
        def n3(vec):
            rr,zz=normalize([-vec[1],vec[0]])
            return np.column_stack([u*rr,np.full(len(u),zz)])
        for i,((r,z,k),(R,Z,_)) in enumerate(zip(rows,rows[1:])):
            n0=t[i] + (t[i-1] if i and np.dot(t[i-1],t[i])>.60 else t[i])
            n1=t[i] + (t[i+1] if i+1<len(t) and np.dot(t[i+1],t[i])>.60 else t[i])
            bridge(circle(r,z),circle(R,Z),k,n3(n0),n3(n1),disk=(r==0))
    # The pin wall terminates exactly where it meets the four needle facets.
    turned([(0,.302,0),(.09,.302,0),(.145,.291,0),(.176,.275,0),
            (.192,.251,0),(.199,.222,0)])
    radial=np.column_stack([u,np.zeros(len(u))])
    pinbase=circle(.199,height_at(.199))
    bridge(circle(.199,.222),pinbase,4,radial,radial)
    cols=np.where((np.roll(u,-1,0)+u)@unit>=0,2,3)
    tip_edge=poly(edge,edge_z)
    bridge(pinbase,tip_edge,cols)
    foot=poly(edge,np.full(len(u),.105))
    bridge(tip_edge,foot,cols)
    # The needle perimeter is part of the dial topology. Flat from each
    # angular perimeter point to the well ring; no blue disk under the needle.
    axial=np.zeros((len(u),3));axial[:,2]=1
    bridge(foot,circle(.785,.105),1,axial,axial)
    # Bevel/rim stops exactly on the midplane of the original case envelope.
    mid=(.302-.179)/2
    turned([(.785,.105,0),(.795,.140,0),(.812,.162,0),(.836,.176,0),
            (.87,.18,0),(.93,.18,0),(.972,.164,0),(.994,.135,0),
            (1,.105,0),(1,mid,0)])
    p=np.array(verts); p[:,2]-=mid; n=np.array(norms); f=np.array(faces)
    rot=np.array([-1,1,-1]); p=np.vstack((p,p*rot)); n=np.vstack((n,n*rot))
    f=np.vstack((f,f+len(verts))); uv=np.tile(uv,(2,1))
    # Match the existing authored -Z front, volume center and per-axis size.
    fac=np.array([-max(orig[:2])/2,max(orig[:2])/2,-orig[2]/np.ptp(p[:,2])])
    p=p*fac+cent; n=normalize(n/fac)
    return p, f, n, uv, atlas
