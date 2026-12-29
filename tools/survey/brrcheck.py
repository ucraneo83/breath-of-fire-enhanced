# brrcheck.py <original> <ours> <bank size> <first bank>: are the original's sound samples still there, byte for byte?
import numpy as np,sys
from collections import Counter
def rd(p): d=open(p,"rb").read(); return d[512:] if len(d)%1024==512 else d
a=rd(sys.argv[1]); b=rd(sys.argv[2]); bs=int(sys.argv[3],16); fb=int(sys.argv[4],16); n=min(len(a),len(b))
A=np.frombuffer(a[:n],np.uint8); C=np.concatenate([[0],np.cumsum(A!=np.frombuffer(b[:n],np.uint8))]); out=[]
for p in range(9):
    H=A[p:n-9:9]; k=len(H); ix=np.arange(k)
    def nxt(m): r=np.where(m,ix,k); return np.minimum.accumulate(r[::-1])[::-1]
    e=nxt((H&1)==1); bad=nxt((H>>4)>12)
    st=np.concatenate([[True],((H[:-1]&1)==1)|((H[:-1]>>4)>12)])      # first block after an end or an illegal header
    for i in np.flatnonzero(st&(e<bad)&(e-ix>=100)).tolist():
        s=p+9*i; t=p+9*(int(e[i])+1); g=A[s:t].reshape(-1,9)
        if len(np.unique(g[:,1:]))>60 and np.mean((g[:,0]&2)==(g[-1,0]&2))>.98: out.append((s,t))
name=lambda s:"%02X:%04X"%(fb+s//bs,s%bs+(0x8000 if bs==0x8000 else 0))
print("sample-like runs",len(out),"bytes",sum(t-s for s,t in out),"by bank",dict(sorted(Counter(name(s)[:2] for s,t in out).items())))
print("changed:",[(name(s),t-s,int(C[t]-C[s])) for s,t in out if C[t]-C[s]] or "none")
