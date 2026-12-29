#!/usr/bin/env python3
"""Breath of Fire II: small edits inside data that is otherwise the same in both ROMs (same distance, a few bytes changed).
The GBA ROM is indexed at every fourth byte only (less memory); a stretch of 16 equal bytes is always found."""
import sys
S=open("roms/bof2/snes/Breath of Fire II (USA).sfc","rb").read(); G=open("roms/bof2/gba/Breath of Fire II (USA).gba","rb").read()
so=lambda o:"%02X:%04X"%(0xC0|o>>16,o&0xFFFF)
K=12; GAP=48; idx={}
for i in range(0,len(G)-K,4):
    k=G[i:i+K]
    if len(set(k))>3: idx.setdefault(k,i)
runs=[]; ed=[]; i=0; near=None
while i<len(S)-K:
    if near is None:
        k=S[i:i+K]; j=idx.get(k) if len(set(k))>3 else None
        if j is None: i+=1; continue
        a,b=i,j
        while a>0 and b>0 and S[a-1]==G[b-1]: a-=1; b-=1
        e,f=i+K,j+K
    else: a,b=near; e,f=a+K,b+K
    while e<len(S) and f<len(G) and S[e]==G[f]: e+=1; f+=1
    if e-a<16 and near is None: i+=1; continue
    if near is not None: ed.append((runs[-1][0]+runs[-1][2],runs[-1][1]+runs[-1][2],a-runs[-1][0]-runs[-1][2],runs[-1][2],e-a))
    runs.append((a,b,e-a)); i=e
    near=next(((e+g,f+g) for g in range(1,GAP+1) if S[e+g:e+g+K]==G[f+g:f+g+K] and len(set(S[e+g:e+g+K]))>2),None)
print("identical stretches",len(runs),"bytes",sum(r[2] for r in runs),"edits",len(ed))
if len(sys.argv)>1:
    with open(sys.argv[1],"w") as o:
        for s,g,n,l,m in ed: print(so(s),hex(g),"len",n,"after",l,"before",m,"| SNES",S[s:s+n].hex(" "),"| GBA",G[g:g+n].hex(" "),file=o)
# what is left when the known kinds are taken away: names of monsters in the two letter codes, pointers of a table that moved
def letters(a,b):        # SNES ASCII, GBA A = 0x2A, a = 0x48, digits 0x20
    def t(c): return c-65+0x2A if 65<=c<=90 else c-97+0x48 if 97<=c<=122 else c-48+0x20 if 48<=c<=57 else None
    return all(x==y or t(x)==y or (t(x) is None and not chr(x).isalnum()) for x,y in zip(a,b))
def moved(s,g,n):        # every difference is a 16-bit pointer lower by the same distance
    import collections
    out=set()
    for al in (0,1):
        q=s-1+al; D=[]
        for k in range(q,s+n,2):
            x=S[k]|S[k+1]<<8; y=G[k-s+g]|G[k-s+g+1]<<8
            if x!=y: D.append((x-y)&0xFFFF)
        if D and len(set(D))==1: out.add(D[0])
    return out
def mixed(s,g,n,by):     # equal bytes and pointers lower by the same distance, in any order
    import functools
    @functools.lru_cache(None)
    def ok(k):
        if k>=s+n: return True
        if S[k]==G[k-s+g] and ok(k+1): return True
        return ((S[k]|S[k+1]<<8)-(G[k-s+g]|G[k-s+g+1]<<8))&0xFFFF==by and ok(k+2)
    return ok(s) or ok(s-1)
TEXT=[]
print("--- left over"); import collections; M=collections.Counter()
for s,g,n,l,m in ed:
    a,b=S[s:s+n],G[g:g+n]
    if 0x59000<=s<0x5A900 and letters(a,b): M["names"]+=1; continue
    d=moved(s,g,n)
    if (s>>16)==1 and any(mixed(s,g,n,k) for k in (0x52,0x33)): M["C1 pointers of moved tables"]+=1; continue
    if (s>>16)==0x25 and 0x25E400<=s<0x25F900: M["E5 places and signs of the closing texts"]+=1; TEXT.append((s,g,n)); continue
    print(so(s),hex(g),"len",n,"after",l,"before",m,"| SNES",a.hex(" "),"| GBA",b.hex(" "),"| moved",[hex(x) for x in d])
print(dict(M)); print("--- inserted or removed bytes")
for (a,b,l),(c,d,m) in zip(runs,runs[1:]):
    g=c-(a+l); h=d-(b+l)
    if g!=h and 0<=g<=64 and 0<=h<=64: print(so(a+l),hex(b+l),"after",l,"before",m,"| SNES",g,S[a+l:c].hex(" "),"| GBA",h,G[b+l:d].hex(" "))
