"""Every stretch of data that both ROMs share, with the values that differ inside it (changed table entries)."""
import sys,numpy as np
s=np.fromfile(sys.argv[1],np.uint8); g=np.fromfile(sys.argv[2],np.uint8)
K=8
def grams(a):
    v=np.lib.stride_tricks.sliding_window_view(a,K); return v.copy().view('<u8').ravel()
gs=grams(s); gg=grams(g)
v=np.lib.stride_tricks.sliding_window_view(s,K); ok=np.ones(len(gs),bool)
st=np.sort(v,axis=1); ok=(np.diff(st,axis=1)!=0).sum(1)>=5            # six different bytes at least
i=np.nonzero(ok)[0]; k=gs[i]; o=np.argsort(k,kind='stable'); k=k[o]; i=i[o]
u=np.concatenate(([True],k[1:]!=k[:-1])); w=np.concatenate((k[1:]!=k[:-1],[True])); one=u&w; k=k[one]; i=i[one]   # only once on SNES
p=np.searchsorted(k,gg); p[p==len(k)]=0; m=k[p]==gg; go=np.nonzero(m)[0]; so=i[p[m]]
d=go.astype(np.int64)-so; o=np.lexsort((so,d)); d=d[o]; so=so[o]
cut=np.nonzero((np.diff(d)!=0)|(np.diff(so)>48))[0]+1; b=np.concatenate(([0],cut)); e=np.concatenate((cut,[len(d)]))
tot=0; out=[]
for x,y in zip(b,e):
    a0=int(so[x]); a1=int(so[y-1])+K; dl=int(d[x])
    if a1-a0<40: continue
    tot+=a1-a0; A=s[a0:a1]; B=g[a0+dl:a1+dl]; n=np.nonzero(A!=B)[0]
    if 0<len(n)<=(a1-a0)*0.4: out.append((a0,a1,dl,n,A,B))
print("shared bytes",tot,"stretches with differences",len(out))
for a0,a1,dl,n,A,B in sorted(out,key=lambda t:t[0]):
    print("SNES %02X:%04X-%04X GBA %06X len %d diff %d:"%(0x80|a0>>15,0x8000|a0&0x7FFF,0x8000|a1&0x7FFF,a0+dl,a1-a0,len(n)),' '.join('%X:%d>%d'%(j,A[j],B[j]) for j in n[:14]))
