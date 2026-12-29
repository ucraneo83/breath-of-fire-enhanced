#!/usr/bin/env python3
"""refs_bof2.py <snes file offset hex>=<gba file offset hex>[:range] ...: who reads a table: SNES long addressing, GBA literals (also inside the table's first <range> bytes)."""
import glob,struct,re,sys,bisect
import numpy as np
S=open("roms/bof2/snes/Breath of Fire II (USA).sfc","rb").read(); G=open(glob.glob("roms/bof2/gba/*.gba")[0],"rb").read(); n=0xBA800//2; H=struct.unpack("<%dH"%n,G[:2*n]); W=np.frombuffer(G[:0xBA800],"<u4")
L=[(2*i,((2*i+4)&~3)+(H[i]&255)*4) for i in range(n) if H[i]>>11==9]; B={}
for i,p in L: B.setdefault(p,[]).append(i)
def lit(v,r):
    k=np.flatnonzero((W>=0x08000000+v)&(W<0x08000000+v+r)); return ["%08X(+%X)"%(0x08000000+u,W[q]-0x08000000-v) for q in k.tolist() for u in B.get(4*q,[])]
for a in sys.argv[1:]:
    a,_,r=a.partition(":"); s,_,g=a.partition("="); r=int(r,16) if r else 1; s=int(s,16)
    f=[]
    for d in range(r):
        v=0xC00000+s+d
        for m in re.finditer(re.escape(bytes([v&255,v>>8&255,v>>16])),S[:0x70000]):
            if m.start() and S[m.start()-1] in (0xBF,0xDF,0x7F,0xFF,0x3F,0x1F,0xAF,0xCF): f.append("%02X:%04X(+%X)"%(0xC0+(m.start()-1>>16),(m.start()-1)&0xFFFF,d))
    print("%06X"%s,"SNES",f[:14],"| GBA",lit(int(g,16),r)[:14] if g else "")
