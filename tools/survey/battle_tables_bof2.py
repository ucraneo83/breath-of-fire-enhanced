#!/usr/bin/env python3
"""battle_tables_bof2.py: the small tables in bank C1 that the SNES battle code (C2) reads: are the same bytes in the GBA ROM?"""
import glob,collections
S=open("roms/bof2/snes/Breath of Fire II (USA).sfc","rb").read(); G=open(glob.glob("roms/bof2/gba/*.gba")[0],"rb").read(); T=collections.defaultdict(list)
for o in range(0x242C0,0x27C00):
    if S[o] in (0xB9,0xBD,0xBE,0xBC,0xD9,0xDD,0x79,0x7D) and 0x8800<=S[o+1]|S[o+2]<<8<0x9400: T[0x10000|S[o+1]|S[o+2]<<8].append(o)
A=sorted(T)
for a,b in zip(A,A[1:]+[A[-1]+32]):
    n=min(b-a,32); d=S[a:a+n]; r=[]; i=G.find(d) if n>3 else -2
    if i<0 and n>3:                                  # as 16-bit values, or half of it
        w=b"".join(bytes([c,0]) for c in d); i=G.find(w); r=["as words"] if i>=0 else r
        if i<0:
            k=next((k for k in range(n,3,-1) if len(set(d[:k]))>1 and G.find(d[:k])>=0),0); r=["first %d of %d: %06X"%(k,n,G.find(d[:k]) if k else 0)]
    print("C1:%04X"%(a&0xFFFF),n,"%06X"%i if i>=0 else "-",*r,d.hex(" ") if i<0 else "","C2:%04X"%(T[a][0]&0xFFFF))
