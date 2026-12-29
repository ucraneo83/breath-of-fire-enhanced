"""Locate the enemy / item / spell tables in BoF2 GBA by their numbers (names differ), then diff."""
import sys, collections, struct, re
snes=open(sys.argv[1],'rb').read(); gba=open(sys.argv[2],'rb').read()
def findall(h,n,cap=30):
    o=[];i=h.find(n)
    while i>=0 and len(o)<cap:o.append(i);i=h.find(n,i+1)
    return o
def locate(label,off,rec,cnt,slices):
    for a,b in slices:
        votes=collections.Counter(); prev=[]; hitrec=0
        for i in range(cnt):
            k=snes[off+i*rec+a:off+i*rec+b]
            if len(set(k))<3: continue
            hs=findall(gba,k)
            if hs: hitrec+=1
            for (j,h0) in prev:
                for h in hs:
                    d=h-h0
                    if d>0 and d%(i-j)==0 and rec//2<=d//(i-j)<=96: votes[(h-i*(d//(i-j)),d//(i-j))]+=1
            prev=[(i,h) for h in hs] or prev
        print(f"[{label}] key bytes {a}..{b}: records hit {hitrec}; top:",[(hex(x),s,v) for (x,s),v in votes.most_common(3)])
locate("enemy",0x59000,32,200,[(8,19),(12,19),(13,20),(27,32),(19,27)])
locate("item",0x70000,16,256,[(12,16),(8,10)])
locate("spell",0x584F0,16,84,[(12,16)])
locate("character",0x87C,64,19,[(8,16),(16,30)])
# what text is in the GBA ROM?
print("\nlong ASCII runs in GBA:")
runs=[(m.start(),m.group()) for m in re.finditer(rb"[A-Za-z0-9 .,'!?\-]{14,}",gba)]
print(len(runs)); 
for o,t in runs[:25]: print(hex(o),t[:90])
for w in (b'Herb',b'Ryu',b'Rand',b'Katt',b'Bow',b'Gonghead',b'Cure',b'HERB',b'RYU'):
    print(w,[hex(x) for x in findall(gba,w,6)])
# relative search: any single-byte encoding, for words of the SNES script
def rel(word):
    d=bytes((word[i+1]-word[i])&255 for i in range(len(word)-1)); import numpy as np
    g=np.frombuffer(gba,dtype=np.uint8); df=(g[1:]-g[:-1]).astype(np.uint8).tobytes()
    return [(hex(p),gba[p]-word[0]) for p in findall(df,d,6)]
for w in (b'onghead',b'tinger',b'xtract',b'iruburu',b'ragon'): print("relative",w,rel(w))
