# Breath of Fire II: names of items, spells, monsters and places, SNES beside GBA.
import re
S=open("roms/bof2/snes/Breath of Fire II (USA).sfc","rb").read(); G=open("roms/bof2/gba/Breath of Fire II (USA).gba","rb").read()
def dec(b): return "".join(chr(c+23) if 0x2A<=c<=0x43 else chr(c+25) if 0x48<=c<=0x61 else chr(c+16) if 0x20<=c<=0x29 else {2:" ",0xEF:"-",0x62:"'",0x45:"!",0xF0:")",0xFF:"-"}.get(c,"{%02X}"%c) for c in b)
def sn(b):
    b=b.split(b"\0")[0]; return "".join(chr(c) if 0x20<c<0x7F else " " if c in(0xFF,0x20) else "{%02X}"%c for c in b).rstrip()
o=0x13BD6C; L=[]
while o<0x13D200: e=G.index(0,o); L.append((o,dec(G[o:e]).rstrip())); o=e+1
print("strings",len(L)); w=[t for _,t in L]
it=[sn(S[0x70000+16*i:][:8]) for i in range(256)]
a=w.index("Herb")-1; g=w[a:a+256]
print("== items that differ"); print([(i,x,y) for i,(x,y) in enumerate(zip(it,g)) if x!=y])
print("after the items:",w[a+250:a+275])
pl=[sn(S[0x55160+8*i:][:8]) for i in range(-2,64)]; b=w.index("Gate"); d=pl.index("Gate"); gp=w[b-d:b-d+66]
print("== places that differ",[(i-2,x,y) for i,(x,y) in enumerate(zip(pl,gp)) if x!=y]); print("SNES places",pl)
sp=[sn(S[0x584F0+16*i:][:8]) for i in range(84)]; c=w.index("Fireball"); d=sp.index("Fireball"); gs=w[c-d:c-d+84]
print("== spells that differ",[(i,x,y) for i,(x,y) in enumerate(zip(sp,gs)) if x!=y])
en=[(sn(S[0x59000+32*i:][:8]),dec(G[0x193774+32*i:][:8].split(b"\0")[0]).rstrip()) for i in range(200)]
print("== monsters that differ",[(i,x,y) for i,(x,y) in enumerate(en) if x!=y])
