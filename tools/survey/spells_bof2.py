#!/usr/bin/env python3
"""spells_bof2.py: Breath of Fire II, the routine of every spell in battle, SNES (C0:CC7A) beside GBA (0x0808D2D4): the numbers each uses."""
import sys,struct,glob
sys.path[:0]=["tools/survey","tools"]; sys.argv=["x","roms/bof2/snes/Breath of Fire II (USA).sfc"]
src=open("tools/survey/flow816.py").read().replace("o=(bank&0x7F)*0x8000+pc-0x8000","o=((bank&0x3F)<<16)|pc"); ns={"__name__":"f","__file__":"tools/survey/flow816.py"}; exec(compile(src,"f","exec"),ns); one=ns["one"]; S=ns["S"]
G=open(glob.glob("roms/bof2/gba/*.gba")[0],"rb").read(); H=lambda o:struct.unpack_from("<H",G,o)[0]; W=lambda o:struct.unpack_from("<I",G,o)[0]
def snes(pc,k=9):
    m,x=0,0; r=[]
    for _ in range(k):
        op,n,t,ln,v=one(0xC2,pc,m,x)
        if op==0xC2: m,x=(0 if v&0x20 else m),(0 if v&0x10 else x)
        if op==0xE2: m,x=(1 if v&0x20 else m),(1 if v&0x10 else x)
        r.append(n+(" "+t if t else ""))
        if n in("RTS","RTL","JMP","BRA"): 
            if n=="BRA" and k>4: pc=v; k-=1; continue
            break
        pc+=ln
    return "|".join(r)
def gba(o,k=11):
    r=[]
    for _ in range(k):
        h=H(o)
        if h>>11==4: r.append("r%d=%d"%(h>>8&7,h&255))
        elif h>>11==5: r.append("cmp%d"%(h&255))
        elif h>>11==9: r.append("r%d=[%X]"%(h>>8&7,W(((o+4)&~3)+(h&255)*4)))
        elif h>>11==0 and h: r.append("lsl%d"%(h>>6&31))
        elif h>>11==1: r.append("lsr%d"%(h>>6&31))
        elif h>>11==0x1E: y=H(o+2); d=(h&0x7FF)<<12|(y&0x7FF)<<1; d-=(1<<23) if d&(1<<22) else 0; r.append("BL %05X"%(o+4+d)); o+=2
        elif h>>11==0x1C: d=(h&0x7FF)<<1; d-=0x1000 if d&0x800 else 0; o=o+4+d; r.append("->"); continue
        elif h>>8==0xBD or h>>7==0x8E: r.append("ret"); break
        o+=2
    return " ".join(r)
n=S.find  # names from the table of spells
last={}
for i in range(1,84):
    a=(S[0xCC7A+2*i]|S[0xCC7B+2*i]<<8)+1; g=W(0x8D2D4+4*(i-1))&0x7FFFFFF; key=(a,g)
    if key in last: last[key].append(i); continue
    last[key]=[i]
for (a,g),L in last.items():
    nm=",".join("%d %s"%(i,S[0x584F0+16*i:][:8].split(b"\0")[0].replace(b"\xff",b" ").decode("latin1")) for i in L[:4]); print("%s\n   S %04X %s\n   G %05X %s"%(nm,a,snes(a),g,gba(g)))
