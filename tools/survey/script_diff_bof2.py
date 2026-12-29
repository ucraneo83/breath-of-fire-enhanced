# Breath of Fire II: every difference between the SNES and the GBA script, message by message (build/t/script_diff.txt).
import sys,collections,difflib,re
sys.path.insert(0,"tools/survey")
from script_pair_bof2 import *
ONE={2:0xFF,3:2,4:5,5:6,9:4,0x0F:0x0C,0x10:0x0D,0xEB:0x3A,0xED:0x2A,0xEE:0x2B,0x62:0x3C,0x63:0x3B,0x45:0x3E,0x46:0x3F,0xEF:0x2D,0xF7:0x3D,0x69:0x7E,0xF0:0x29}
TWO={6:7,7:8,8:0x0B,0x0A:9,0x0B:0x0A,0x0E:0x11,0x11:0x13,0x12:0x12}
def gba(n):
    b=G[P[n]:gend(n)]; r=[]; i=0
    while i<len(b):
        c=b[i]
        if c==0: r.append(1); break
        if c in TWO: r.append((TWO[c],b[i+1])); i+=2; continue
        if 0x20<=c<=0x29: r.append(c+16); i+=1; continue
        if c in(0x0C,0x0D,1): r.append(("g",c,b[i+1] if i+1<len(b) else -1)); i+=1; continue
        r.append(c+23 if 0x2A<=c<=0x43 else c+25 if 0x48<=c<=0x61 else ONE.get(c,("g",c))); i+=1
    return r
NM={0xFF:" ",2:"/",1:"#",4:"|",0x3D:"·",0x3A:'"',0x2D:".",0x2E:":",0x3E:"!",0x3B:",",0x3C:"'",0x3F:"?",0x0C:"~",0x0D:"^",0x2A:"”"}
def sh(t): return "".join(NM.get(c) or (chr(c) if isinstance(c,int) and 0x30<=c<=0x7A else "{%s}"%("%02X"%c if isinstance(c,int) else "%s"%".".join(str(d) if isinstance(d,str) else "%02X"%d for d in c))) for c in t)
def pairs():
    for n in range(4096):
        ge=n<4095 and P[n]==P[n+1]; se=Q[n]==Q[n+1] and True
        yield n,([] if se else snes(n,send(n))),([] if ge else gba(n))
if __name__=="__main__":
    kinds=collections.Counter(); unk=collections.Counter(); out=[]
    for n,a,b in pairs():
        if a==b: kinds["equal"]+=1; continue
        for x in b:
            if isinstance(x,tuple) and x[0]=="g": unk[x]+=1
        sa,sb=sh(a),sh(b); L=lambda s:re.sub(r"[^A-Za-z]","",re.sub(r"\{[^}]*\}","",s))
        k="one empty" if not a or not b else "letters" if L(sa)!=L(sb) else "signs"; kinds[k]+=1; out.append((k,n,sa,sb))
    print(kinds); print("codes of the GBA without a meaning yet",unk.most_common(40))
    # short view: only the part that changes
    with open("build/t/script_short.txt","w",encoding="utf-8") as f:
        for k,n,x,y in out:
            i=0
            while i<min(len(x),len(y)) and x[i]==y[i]: i+=1
            j=0
            while j<min(len(x),len(y))-i and x[-1-j]==y[-1-j]: j+=1
            i=max(0,i-14); e=max(0,j-14); f.write(f"{n} S[{x[i:len(x)-e]}] G[{y[i:len(y)-e]}]\n")
    with open("build/t/script_diff.txt","w",encoding="utf-8") as f:
        for k,n,a,b in out: f.write(f"[{k}] {n}\n  S {a}\n  G {b}\n")
