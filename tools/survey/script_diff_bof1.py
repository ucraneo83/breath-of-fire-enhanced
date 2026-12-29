# Breath of Fire (I): every difference between the SNES and the GBA script (build/t/script1_short.txt, words only; script1_breaks.txt).
import sys,collections
sys.path.insert(0,"tools/survey")
from script_pair_bof1 import *
ONE={2:0x7F,3:2,4:5,5:6,9:4,0x62:0x29,0x63:0x25,0x64:0x27,0x65:0x28,0x45:0x3E,0x46:0x3F,0xEF:0x3C,0xF7:0x3C,0xF0:0x2D,0x68:0x26}
TWO={6:7,7:8,8:0xD,0xA:9,0xB:0xA,0xC:0xB,0xD:0xC}
def gba(n):
    b=G[P[n]:P[n]+1500]; r=[]; i=0
    while i<len(b):
        c=b[i]
        if c==0: r.append(1); break
        if c in TWO: r.append((TWO[c],b[i+1])); i+=2; continue
        r.append(c+0x57+0x40 if 0x2A<=c<=0x43 else c+0x39 if 0x48<=c<=0x61 else c+16 if 0x20<=c<=0x29 else ONE.get(c,("g",c))); i+=1
    return r
SAME={0x24:0x28,0x2E:0x3C}                     # closing quotation mark, a second full stop: the GBA has one sign for both
def trim(t):                                    # without the GBA's space at the start of a page
    r=[]
    for c in t:
        if c==0x7F and (not r or r[-1]==4): continue
        r.append(SAME.get(c,c))
    return r
NM={0x7F:" ",2:"/",1:"#",4:"|",5:"*",0x3C:".",0x3E:"!",0x25:",",0x29:"'",0x3F:"?",0x27:":",0x2D:"-",0x28:'"',0x26:";"}
def sh(t): return "".join(NM.get(c) or (chr(c-32) if isinstance(c,int) and 0x81<=c<=0x9A else chr(c-128) if isinstance(c,int) and 0xC1<=c<=0xDA else chr(c) if isinstance(c,int) and 0x30<=c<=0x39 else "{%s}"%("%02X"%c if isinstance(c,int) else ".".join(d if isinstance(d,str) else "%02X"%d for d in c))) for c in t)
def flow(t):                                    # words only: new lines and pages count as a space, never two spaces
    r=[]
    for c in t:
        c=0x7F if c in(2,4) else c
        if c==0x7F and (not r or r[-1]==0x7F): continue
        r.append(c)
    while len(r)>1 and r[-1]==1 and r[-2]==0x7F: del r[-2]
    return r
CQ=collections.Counter(Q); CP=collections.Counter(P); DS={n for n in range(N) if CQ[Q[n]]>8}; DG={n for n in range(N) if CP[P[n]]>8}    # dummy addresses
A={n:(trim(snes(n)),trim(gba(n))) for n in range(N)}
if __name__=="__main__":
    K=collections.Counter(); unk=collections.Counter(); W=[]; B=[]
    for n,(a,b) in A.items():
        unk.update(c for c in b if isinstance(c,tuple) and c[0]=="g")
        k="unused in both" if n in DS and n in DG else "only on GBA" if n in DS else "equal" if a==b else "only breaks" if flow(a)==flow(b) else "words"; K[k]+=1
        if k=="words": W.append(n)
        if k=="only breaks": B.append(n)
    print(K); print("codes without a meaning yet",unk.most_common(30))
    def short(x,y,m=16):
        i=0
        while i<min(len(x),len(y)) and x[i]==y[i]: i+=1
        j=0
        while j<min(len(x),len(y))-i and x[-1-j]==y[-1-j]: j+=1
        i=max(0,i-m); e=max(0,j-m); return sh(x[i:len(x)-e]),sh(y[i:len(y)-e])
    print("only on GBA:",*["%d [%s]"%(n,sh(A[n][1])) for n in range(N) if n in DS and n not in DG],sep="\n  "); print("dummy numbers",len(DS),len(DG),sorted(DG-DS)[:20])
    for f,L in (("words",W),("breaks",B)):
        with open(f"build/t/script1_{f}.txt","w",encoding="utf-8") as h:
            for n in L: h.write("%d S[%s] G[%s]\n"%((n,)+(short(flow(A[n][0]),flow(A[n][1])) if f=="words" else short(*A[n]))))
