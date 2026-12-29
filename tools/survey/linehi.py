# lin.py C2:a-b ... : straight disassembly from just after the RTS before a, following REP/SEP
import sys
sys.path[:0]=["tools/survey","tools"]; R=sys.argv[1:]; sys.argv=["x","roms/bof2/snes/Breath of Fire II (USA).sfc"]
src=open("tools/survey/flow816.py").read().replace("o=(bank&0x7F)*0x8000+pc-0x8000","o=((bank&0x3F)<<16)|pc"); ns={"__name__":"f","__file__":"tools/survey/flow816.py"}; exec(compile(src,"f","exec"),ns); one=ns["one"]
for r in R:
    b,q=r.split(":"); a,e=[int(v,16) for v in q.split("-")]; b=int(b,16); m,x=1,0; L=[]
    while a<e:
        op,n,t,ln,v=one(b,a,m,x)
        if op==0xC2: m,x=(0 if v&0x20 else m),(0 if v&0x10 else x)
        if op==0xE2: m,x=(1 if v&0x20 else m),(1 if v&0x10 else x)
        L.append(("%04X "%a if (not L or L[-1].endswith(("RTS","RTL")) or n[0]=="B" and 0) else "")+n+(" "+t if t else "")); a+=ln
    print("##",r,"|".join(L))
