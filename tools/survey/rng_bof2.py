#!/usr/bin/env python3
"""rng_bof2.py snes | gba 0x802236c=rnd 0x80220f8=chance: Breath of Fire II, every place that draws a random number, with the numbers used right after it."""
import re,struct,sys,glob
sys.path[:0]=["tools/survey","tools"]
if sys.argv[1]=="snes":
    sys.argv=["x","roms/bof2/snes/Breath of Fire II (USA).sfc"]
    src=open("tools/survey/flow816.py").read().replace("o=(bank&0x7F)*0x8000+pc-0x8000","o=((bank&0x3F)<<16)|pc"); ns={"__name__":"f","__file__":"tools/survey/flow816.py"}; exec(compile(src,"f","exec"),ns); one=ns["one"]; S=ns["S"]
    for t,nm in ((0x648B,"rnd"),(0x64A6,"chance")):
        for m in re.finditer(bytes([0x22,t&255,t>>8,0xC0]),S):
            o=m.start(); b=0xC0+(o>>16); pc=(o&0xFFFF)+4; mm,x=1,0; r=[]
            for _ in range(9):
                try: op,n,tx,ln,v=one(b,pc,mm,x)
                except Exception: break
                if op==0xC2: mm,x=(0 if v&0x20 else mm),(0 if v&0x10 else x)
                if op==0xE2: mm,x=(1 if v&0x20 else mm),(1 if v&0x10 else x)
                if n in("JSL","JSR","JML","BRA","PLA","PHA") : r.append(n+(" "+tx if tx else ""))
                elif tx.startswith("#") and n not in("REP","SEP"): r.append(n+tx[1:])
                elif n in("ASL","LSR","DEC","INC") and not tx: r.append(n)
                if n in("RTS","RTL","JMP","JML"): break
                pc+=ln
            pre=S[max(0,o-4):o].hex(" "); print("%02X:%04X"%(b,o&0xFFFF),nm,"[%s]"%pre," ".join(r))
else:
    G=open(glob.glob("roms/bof2/gba/*.gba")[0],"rb").read(); n=0xBA800//2; H=struct.unpack("<%dH"%n,G[:2*n])
    T={int(a,16)&0x7FFFFFF:nm for a,nm in (z.split("=") for z in sys.argv[2:])}
    for i in range(n-1):
        x,y=H[i],H[i+1]
        if x&0xF800==0xF000 and y&0xF800==0xF800:
            d=((x&0x7FF)<<12|(y&0x7FF)<<1); d-=(1<<23) if d&(1<<22) else 0
            if 2*i+4+d not in T: continue
            r=[]; k=i+2
            for _ in range(14):
                h=H[k]
                if h>>13==1: r.append(["mov","cmp","add","sub"][h>>11&3]+"%d"%(h&255))
                elif h>>11==0: r.append("lsl%d"%(h>>6&31))
                elif h>>11==1: r.append("lsr%d"%(h>>6&31))
                elif h>>6==0x100: r.append("and")
                elif h&0xF800==0xF000: r.append("BL"); k+=1
                elif h&0xFF00==0xBD00 or h&0xFF80==0x4700: break
                k+=1
            p=[]
            for h in H[i-3:i]:
                if h>>13==1: p.append(["mov","cmp","add","sub"][h>>11&3]+"%d"%(h&255))
            o=i
            while o>0 and H[o]>>8!=0xB5: o-=1
            print("%08X"%(0x08000000+2*i),"in %08X"%(0x08000000+2*o),T[2*i+4+d],p," ".join(r))
