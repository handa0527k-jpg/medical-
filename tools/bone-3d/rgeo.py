# Region geometry helpers: geodesic discs, paths, loops on BodyParts3D meshes (three.js coords, model units)
import json,base64,numpy as np,trimesh,scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
import os; ROOT=os.environ.get('B3ROOT','./')

class Bone:
    def __init__(s,id,v,f):
        s.id=id;s.v=v;s.f=f
        key=np.round(v*32767).astype(np.int64);_,s.w,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
        s.inv=inv.ravel()               # original vertex -> welded index
        s.W=v[s.w];n=len(s.W)
        ff=s.inv[f];s.ff=ff
        e=np.vstack([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]);e=np.sort(e,1);e=np.unique(e[e[:,0]!=e[:,1]],axis=0)
        L=np.linalg.norm(s.W[e[:,0]]-s.W[e[:,1]],axis=1)
        s.G=sp.coo_matrix((np.r_[L,L],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr()
        tm=trimesh.Trimesh(s.W,ff,process=False);s.tm=tm
        fn=tm.face_normals;vn=np.zeros_like(s.W)
        for k in range(3):np.add.at(vn,ff[:,k],fn)
        s.N=vn/np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12)
        s.kd=cKDTree(s.W)
    def near(s,p,k=3):
        d,i=s.kd.query(p,k=k);return np.atleast_1d(i),np.atleast_1d(d)
    def geo(s,pts,lim=np.inf):
        # multi-source geodesic distance from points (approx: seed = 3 nearest vertices + offset)
        n=len(s.W);G=s.G.tolil(copy=True);G.resize(n+1,n+1)
        for p in np.atleast_2d(pts):
            i,d=s.near(p,4)
            for a,b in zip(i,d):G[n,a]=min(G[n,a] if G[n,a] else 1e9,b+1e-9)
        D=dijkstra(G.tocsr(),indices=n,limit=lim)
        return D[:n]
    def path(s,a,b):
        ia=s.near(a,1)[0][0];ib=s.near(b,1)[0][0]
        D,P=dijkstra(s.G,indices=ia,return_predecessors=True)
        out=[ib]
        while out[-1]!=ia and out[-1]>=0:out.append(P[out[-1]])
        return s.W[out[::-1]]

def load(u):
    m=json.load(open(ROOT+f'site/m/{u}.json'));buf=base64.b64decode(m['data']);B={}
    for b in m['bones']:
        p=np.frombuffer(buf,np.int16,b['nv']*3,b['o']).reshape(-1,3)/32767.
        f=np.frombuffer(buf,np.uint16,b['nf']*3,b['o']+b['nv']*6).reshape(-1,3).astype(np.int64)
        v=np.stack([p[:,0],p[:,2],-p[:,1]],1);B[b['id']]=Bone(b['id'],v,f)
    return m,B

def smooth_project(P,bones,it=2,maxn=60):
    P=np.asarray(P,float)
    for _ in range(it):
        if len(P)<3:break
        Q=[P[0]]
        for a,b in zip(P[:-1],P[1:]):Q+= [a*.75+b*.25,a*.25+b*.75]
        Q.append(P[-1]);P=np.array(Q)
    # resample by arc length
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    n=int(min(maxn,max(2,d[-1]/0.004+1)))
    t=np.linspace(0,d[-1],n);P=np.stack([np.interp(t,d,P[:,k]) for k in range(3)],1)
    # project to nearest surface among bones
    best=None
    for b in bones:
        c,dist,_=trimesh.proximity.closest_point(b.tm,P)
        if best is None:best=(c,dist)
        else:
            m=dist<best[1];best[0][m]=c[m];best[1][m]=dist[m]
    return best[0]

def enc(mask):
    # bool array -> [offset, base64 bitset]
    idx=np.nonzero(mask)[0]
    if not len(idx):return None
    o=int(idx[0]);bits=np.zeros(int(idx[-1])-o+1,np.uint8);bits[idx-o]=1
    return [o,base64.b64encode(np.packbits(bits,bitorder='little').tobytes()).decode()]
