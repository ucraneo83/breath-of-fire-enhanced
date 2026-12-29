#!/usr/bin/env python3
"""gifts_bof1.py <gba rom> <asm out>: the four items only the GBA has (src/bof1/drops.asm): values and names from the user's GBA ROM, names with the
signs the rewritten text uses for the kinds of gear. The file made is never published."""
import sys
G=open(sys.argv[1],"rb").read(); ITEMS=[(14,0x5B),(111,0xBF),(153,0xC0),(220,0xE7)]       # S.Arms, S.Armor, S.Shld, S.Helm, counted from the BronzSD; sign of the kind
def nth(o,k):
    for _ in range(k): o=G.index(0,o)+1
    return G[o:G.index(0,o)]
sn=lambda b:bytes(c+0x97 if 0x2A<=c<=0x43 else c+0x39 if 0x48<=c<=0x61 else {0xEF:0x3C}[c] for c in b)
out=["; made by tools/gifts_bof1.py from the GBA ROM; never publish"]
for i,sign in ITEMS:
    w=i<95; o=0x220B14+16*i if w else 0x21F684+16*(i-95); r=G[o:o+8]; assert r[0]==(0x40 if w else {111:0x44,153:0x48,220:0x42}[i]) and r[3]==(3 if w else 4) and r[4]==0
    n=bytes([sign])+sn(nth(0x14F735,i) if w else nth(0x14FB50,i-95)); assert len(n)<=8
    out.append("org $%06X : db %s"%(0xA7E210+16*i,",".join("$%02X"%c for c in n.ljust(8,b"\0")+r)))
open(sys.argv[2],"w").write("\n".join(out)+"\n"); print("the four items written")
