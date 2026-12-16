import sys,numpy as np,trimesh;sys.path.insert(0,'.')
from mesh import load
m,B=load('skull');s=m['s']
SK=[k for k in B if k!='mand'];M=trimesh.util.concatenate([B[k] for k in SK]);lab=np.concatenate([[k]*len(B[k].faces) for k in SK])
def hit(o,d):
    o=np.array(o,float)/s;d=np.array(d,float);d/=np.linalg.norm(d)
    loc,ri,ti=M.ray.intersects_location([o],[d],multiple_hits=True)
    if not len(loc):return []
    t=(loc-o)@d;j=np.argsort(t);return [(round(float(t[i]*s),1),(loc[i]*s).round(1).tolist(),lab[ti[i]]) for i in j]
