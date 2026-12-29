# Breath of Fire II: decodes the 4,096 numbered messages of both versions and learns the GBA's codes from equal ones.
import struct,collections,json,sys,difflib
S=open("roms/bof2/snes/Breath of Fire II (USA).sfc","rb").read(); G=open("roms/bof2/gba/Breath of Fire II (USA).gba","rb").read()
TH=[struct.unpack_from("<H",S,0x22DDF2+2*i)[0] for i in range(3)]
def snes_raw(n):
    b=0x29+sum(n>=t for t in TH); o=struct.unpack_from("<H",S,0x22E000+2*n)[0]; return b<<16|o
def dic(k):
    o=0x22D000+struct.unpack_from("<H",S,0x22DE00+2*k)[0]; return S[o+1:o+1+S[o]]
OPS={3:1,7:1,8:1,9:1,0xA:1,0xB:1,0x11:1,0x12:1,0x13:1}
def snes(n,end):
    o=snes_raw(n); r=[]
    while o<end:
        c=S[o]
        if c==3: r+=list(dic(S[o+1])); o+=2; continue
        k=OPS.get(c,0)
        if c==8: r.append((8,S[o+1])); o+=2; continue
        r.append((c,)+tuple(S[o+1:o+1+k]) if k else c); o+=1+k
        if c==1: break
    return r
P=[struct.unpack_from("<I",G,0x1894B4+4*i)[0]&0x1FFFFFF for i in range(4096)]
def gend(n):
    q=sorted(set(P)); import bisect; i=bisect.bisect_right(q,P[n]); return q[i] if i<len(q) else 0x1894B4
Q=[snes_raw(n) for n in range(4096)]+[0x2CADA6]
def send(n):
    b=Q[n]>>16; m=[q for q in Q if q>Q[n] and q>>16==b]; return min(m) if m else 0x2CADA6
if __name__=="__main__":
    print("thresholds",[hex(t) for t in TH]); same_start=sum(P[i]==P[i+1] for i in range(4095)); print("GBA empty",same_start,"SNES empty",sum(Q[i]==Q[i+1] for i in range(4095)))
    # letters only, positions of what stands between them
    sl=lambda c:isinstance(c,int) and (0x41<=c<=0x5A or 0x61<=c<=0x7A); gl=lambda c:0x2A<=c<=0x43 or 0x48<=c<=0x61
    st=lambda c:chr(c); gt=lambda c:chr(c+23) if c<0x44 else chr(c+25)
    M=collections.defaultdict(collections.Counter); eq=0
    for n in range(4096):
        if n and P[n]==P[n-1] or Q[n]==Q[n+1]: continue
        a=snes(n,send(n)); b=G[P[n]:gend(n)]
        def seg(x,l,t):
            w="";cur=[];out=[]
            for c in x:
                if l(c): out.append(tuple(cur)); cur=[]; w+=t(c)
                else: cur.append(c)
            out.append(tuple(cur)); return w,out
        wa,oa=seg(a,sl,st); wb,ob=seg(b,gl,gt)
        if wa==wb and wa:
            eq+=1
            for x,y in zip(oa,ob):
                if x or y: M[y][x]+=1
    print("messages with exactly the same letters",eq)
    f=lambda t:" ".join("%02X"%c if isinstance(c,int) else "<"+" ".join("%02X"%d for d in c)+">" for c in t)
    for y,c in sorted(M.items(),key=lambda z:-sum(z[1].values()))[:70]: print("GBA",f(y),"=",[(f(x),k) for x,k in c.most_common(4)])
