#!/usr/bin/env python3
"""flow816.py <LoROM rom> <bank:addr> [bank:addr ...]: disassembles a routine by following its branches, keeping
track of the 8/16 bit states (REP, SEP), so that no data or wrong widths are read as code. Entry: A 8 bits, X/Y 16.
Options: m16 / x8 after the addresses change the entry state. Calls are shown, not followed."""
import sys; sys.path.insert(0,__file__.rsplit("/",2)[0])
from dis816 import N,A,L,F
S=open(sys.argv[1],"rb").read(); M=1; X=0
if "m16" in sys.argv: M=0
if "x8" in sys.argv: X=1
def one(bank,pc,m,x):
    o=(bank&0x7F)*0x8000+pc-0x8000; op=S[o]; k=A[op]; ln=L.get(k)
    if k in("m","x"): w=m if k=="m" else x; ln=1 if w else 2
    v=int.from_bytes(S[o+1:o+1+ln],"little")
    if k in("m","x"): t="#$%0*X"%(ln*2,v)
    elif k=="r": v=(pc+2+(v-256 if v>127 else v))&0xFFFF; t="$%04X"%v
    elif k=="rl": v=(pc+3+(v-65536 if v>32767 else v))&0xFFFF; t="$%04X"%v
    elif k=="mv": t="$%02X,$%02X"%(v>>8,v&255)
    else: t=F[k]%v if k in F else ""
    return op,N[op],t,ln+1,v
def routine(bank,start,m=1,x=0,limit=700):
    seen={}; todo=[(start,m,x)]
    while todo and len(seen)<limit:
        pc,m,x=todo.pop()
        while pc not in seen and len(seen)<limit:
            op,n,t,ln,v=one(bank,pc,m,x); seen[pc]=(n,t,ln,op)
            if op==0xC2: m,x=(0 if v&0x20 else m),(0 if v&0x10 else x)
            if op==0xE2: m,x=(1 if v&0x20 else m),(1 if v&0x10 else x)
            if n in("BPL","BMI","BVC","BVS","BCC","BCS","BNE","BEQ"): todo.append((v,m,x))
            if op in(0x80,0x82,0x4C): pc=v; continue
            if op in(0x60,0x6B,0x40,0x6C,0x7C,0x5C,0xDC): break
            pc+=ln
    return seen
if __name__=="__main__":
    for a in sys.argv[2:]:
        if ":" not in a: continue
        b,p=a.split(":"); b=int(b,16); r=routine(b,int(p,16),M,X); tg={int(t[1:],16) for n,t,l,o in r.values() if n[0]=="B" and n not in("BIT","BRK") and t.startswith("$")}|{int(t[1:],16) for n,t,l,o in r.values() if o==0x4C}
        out=[]; last=None
        for pc in sorted(r):
            n,t,ln,op=r[pc]
            if last is not None and pc!=last: out.append("~")
            out.append(("%04X: "%pc if pc in tg or last is None or pc!=last else "")+(n+" "+t).strip()); last=pc+ln
        print("## %s (%d instructions)"%(a,len(r))); print(" | ".join(out))
