import json,base64,numpy as np,trimesh
def load(u,root='/tmp/claude-0/s/745602630672/scratchpad/b3/site/m/'):
    m=json.load(open(root+u+'.json'));buf=base64.b64decode(m['data']);out={}
    for b in m['bones']:
        p=np.frombuffer(buf,np.int16,b['nv']*3,b['o']).reshape(-1,3)/32767.
        dt=np.uint16 if b['nv']<65536 else np.uint32
        f=np.frombuffer(buf,dt,b['nf']*3,b['o']+b['nv']*6).reshape(-1,3).astype(np.int64)
        v=np.stack([p[:,0],p[:,2],-p[:,1]],1)
        out[b['id']]=trimesh.Trimesh(v,f,process=False)
    return m,out
