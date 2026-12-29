#!/usr/bin/env python3
"""Breath of Fire (I): small edits inside data that is otherwise the same in both ROMs (same distance, a few bytes changed)."""
import sys,collections
S=open("roms/bof1/snes/Breath of Fire (USA).sfc","rb").read(); G=open("roms/bof1/gba/Breath of Fire (USA).gba","rb").read()
so=lambda o:"%02X:%04X"%(0x80|o>>15,0x8000|o&0x7FFF)
K=12; idx={}
for i in range(0,len(G)-K):
    k=G[i:i+K]
    if len(set(k))>3: idx.setdefault(k,i)
runs=[]; i=0
while i<len(S)-K:
    k=S[i:i+K]; j=idx.get(k) if len(set(k))>3 else None
    if j is None: i+=1; continue
    a,b=i,j
    while a>0 and b>0 and S[a-1]==G[b-1]: a-=1; b-=1
    e,f=i+K,j+K
    while e<len(S) and f<len(G) and S[e]==G[f]: e+=1; f+=1
    if e-a>=16: runs.append((a,b,e-a)); i=e
    else: i+=1
print("identical stretches",len(runs),"bytes",sum(r[2] for r in runs))
ed=[]
for (a,b,l),(c,d,m) in zip(runs,runs[1:]):
    g=c-(a+l); h=d-(b+l)
    if g==h and 0<g<=48: ed.append((a+l,b+l,g,l,m))
print("edits:",len(ed))
for s,g,n,l,m in ed: print(so(s),hex(g),"after",l,"before",m,"| SNES",S[s:s+n].hex(" "),"| GBA",G[g:g+n].hex(" "))
