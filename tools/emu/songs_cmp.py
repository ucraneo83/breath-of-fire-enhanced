"""songs_cmp.py 1|2 : compares what songs.py recorded from the original cartridge and from our build"""
import sys,glob,collections,numpy as np
g=sys.argv[1]; A={};B={}
for d,w in ((A,"orig"),(B,"ours")):
    for f in sorted(glob.glob(f"build/snd/{g}_{w}_*.npz")): d.update(np.load(f))
N=sorted(int(k[3:]) for k in A if k.startswith("m1_")); C=collections.Counter(); same=0; bad=[]; worst=1; shift=collections.Counter(); silent=[]
for n in N:
    d=np.flatnonzero(A[f"m2_{n}"]!=B[f"m2_{n}"]); C.update((d>>8).tolist())
    x=A[f"a_{n}"].astype(float).reshape(-1,2).sum(1); y=B[f"a_{n}"].astype(float).reshape(-1,2).sum(1); m=min(len(x),len(y)); x,y=x[:m],y[:m]
    if abs(x).mean()<20: silent.append("%x"%n); continue
    if (x==y).all(): same+=1; continue
    k=1<<(2*m-1).bit_length(); c=np.fft.irfft(np.fft.rfft(x,k)*np.conj(np.fft.rfft(y,k)),k); s=int(np.argmax(c)); s=s-k if s>k//2 else s
    p,q=(x[s:],y[:m-s]) if s>=0 else (x[:m+s],y[-s:]); r=float((p*q).sum()/np.sqrt((p*p).sum()*(q*q).sum())); shift[round(s/32)]+=1; worst=min(worst,r)
    if r<.98: bad.append(("%x"%n,round(r,3),"shift ms %d"%(s/32),"mem",len(d)))
print("game",g,"songs",len(N),"sample for sample the same",same,"silent in both",silent)
print(" the others: worst match",round(worst,4),"shifts in ms",sorted(shift.items())[:12],"below .98:",bad)
print(" sound memory pages that differ (page: songs*bytes)",{hex(k):v for k,v in sorted(C.items())})
