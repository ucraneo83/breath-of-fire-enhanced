#!/usr/bin/env python3
"""Breath of Fire (I): every place that draws a random number or multiplies, with the numbers used right after it."""
import re,struct,sys,collections
sys.argv=["x","roms/bof1/snes/Breath of Fire (USA).sfc"]; sys.path.insert(0,"tools/survey"); sys.path.insert(0,"tools")
import flow816 as F
S=F.S; G=open("roms/bof1/gba/Breath of Fire (USA).gba","rb").read(); so=lambda o:"%02X:%04X"%(0x80|o>>15,0x8000|o&0x7FFF)
def after(b,pc,k=9):                             # straight on from the call: the numbers of AND, CMP, ADC, SBC, ORA and shifts
    r=[]; m,x=1,0
    for _ in range(k):
        op,n,t,ln,v=F.one(b,pc,m,x)
        if op==0xC2: m,x=(0 if v&0x20 else m),(0 if v&0x10 else x)
        if op==0xE2: m,x=(1 if v&0x20 else m),(1 if v&0x10 else x)
        if t.startswith("#") and n not in("REP","SEP") and not(n=="LDA" and v==0): r.append(n+t[1:])
        elif n in("ASL","LSR","DEC","INC") and not t: r.append(n)
        if n in("RTS","RTL","JMP"): break
        pc+=ln
    return " ".join(r)
def snes(a):
    return [(m.start(),after(m.start()>>15,(0x8000|m.start()&0x7FFF)+4)) for m in re.finditer(bytes([0x22,a&255,a>>8&255,a>>16]),S)]
H=struct.unpack("<%dH"%(0xA8000//2),G[:0xA8000]); C=collections.defaultdict(list)
for i in range(len(H)-1):
    x,y=H[i],H[i+1]
    if x&0xF800==0xF000 and y&0xF800==0xF800:
        d=((x&0x7FF)<<12|(y&0x7FF)<<1); d-=(1<<23) if d&(1<<22) else 0; C[2*i+4+d].append(2*i)
def start(o):
    while o>0 and G[o+1]!=0xB5: o-=2
    return o
def gafter(o,k=14):
    r=[]; o+=4
    for _ in range(k):
        h=H[o//2]
        if h>>11==0b00100: r.append("mov%X"%(h&255)); 
        elif h>>11==0b00101: r.append("CMP%X"%(h&255))
        elif h>>11 in(0b00110,0b00111): r.append(("add" if h>>11==6 else "sub")+"%X"%(h&255))
        elif h>>11 in(0,1) and h>>6&31: r.append(("lsl" if h>>11==0 else "lsr")+"%d"%(h>>6&31))
        elif h>>6==0b0100000000: r.append("AND")
        elif h>>6==0b0100001100: r.append("ORR")
        elif h>>8==0xBD or h==0x4770 or h>>8==0xE0: break
        o+=2
    return " ".join(r)
if __name__=="__main__":
    a=snes(0x80C9C0); b=C[0x3104]; print("RANDOM: SNES",len(a),"GBA",len(b))
    print("\n".join("S %s  %s"%(so(o),t) for o,t in a)); print("\n".join("G %05X in %05X  %s"%(o,start(o),gafter(o)) for o in b))
