#!/usr/bin/env python3
"""tabref_bof1.py <SNES bank:addr> <length> ...: finds the same table in the GBA ROM and the functions that use it."""
import sys,struct
S=open("roms/bof1/snes/Breath of Fire (USA).sfc","rb").read(); G=open("roms/bof1/gba/Breath of Fire (USA).gba","rb").read()
def start(a):
    o=a-(a&1)
    while o>0 and G[o+1]!=0xB5: o-=2
    return o
W=struct.unpack("<%dI"%(0xA8000//4),G[:0xA8000])
for a,l in zip(sys.argv[1::2],sys.argv[2::2]):
    b,p=a.split(":"); o=(int(b,16)&0x7F)<<15|int(p,16)&0x7FFF; l=int(l,0); t=S[o:o+l]; at=[]; i=G.find(t)
    while i>=0 and len(at)<6: at.append(i); i=G.find(t,i+1)
    r=[]
    for x in at:
        for d in range(0,4): r+=[(4*k,d) for k,w in enumerate(W) if w==0x08000000+x+d]
    print(a,t[:12].hex(" "),"GBA",[hex(x) for x in at],"used by",sorted({hex(0x08000000+start(k)) for k,d in r}),"literals",[(hex(k),d) for k,d in r][:6])
