# Breath of Fire (I): decodes the 1,792 numbered messages of both versions and learns the GBA's codes from equal ones.
import struct,collections,bisect
S=open("roms/bof1/snes/Breath of Fire (USA).sfc","rb").read(); G=open("roms/bof1/gba/Breath of Fire (USA).gba","rb").read()
N=1792
off=lambda b,a:(b&0x7F)<<15|a&0x7FFF
def addr(n,R=S):                                # file offset of message n: table 8E:F000, bank 8C up to $11F, then 8D; $8000 set = next bank
    v=struct.unpack_from("<H",R,0x77000+2*n)[0]; b=0x8C if n<0x120 else 0x8D
    return off(b+1,v) if v&0x8000 else off(b,v|0x8000)
DB=off(0x8C,0xB400)
def dic(k,R=S):                                 # a word: 8C:B400 + offset, ends with 03
    o=DB+struct.unpack_from("<H",R,DB+2*k)[0]; return R[o:R.index(3,o)]
OPS={3:1,7:1,8:1,9:1,0xA:1,0xB:1,0xC:1,0xD:1}
Q=[addr(n) for n in range(N)]; QS=sorted(set(Q))
def send(n): i=bisect.bisect_right(QS,Q[n]); return QS[i] if i<len(QS) else Q[n]+400
def snes(n,end=None,R=S):
    o=addr(n,R); r=[]; end=end or o+1500            # up to its end mark: other numbers may point into the middle
    while o<end:
        c=R[o]
        if c==3: r+=list(dic(R[o+1],R)); o+=2; continue
        k=OPS.get(c,0); r.append((c,)+tuple(R[o+1:o+1+k]) if k else c); o+=1+k
        if c==1: break
    return r
P=[struct.unpack_from("<I",G,0x117DD4+4*n)[0]-0x08000000 for n in range(N)]; PS=sorted(set(P))
def gend(n): i=bisect.bisect_right(PS,P[n]); return PS[i] if i<len(PS) else 0x117DD4
if __name__=="__main__":
    print("word list entries: first offset",hex(struct.unpack_from("<H",S,DB)[0]),"-> words",struct.unpack_from("<H",S,DB)[0]//2)
    print("last text byte",hex(max(Q)),"numbers that share a text: SNES",N-len(QS),"GBA",N-len(PS))
    sl=lambda c:isinstance(c,int) and (0x81<=c<=0x9A or 0xC1<=c<=0xDA); gl=lambda c:0x2A<=c<=0x43 or 0x48<=c<=0x61
    st=lambda c:chr(c-32) if c<0xC0 else chr(c-128); gt=lambda c:chr(c+23) if c<0x44 else chr(c+25)
    M=collections.defaultdict(collections.Counter); eq=0; ex=[]
    for n in range(N):
        a=snes(n); b=G[P[n]:gend(n)]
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
        elif len(ex)<8 and n%40==0: ex.append((n,wa[:90],wb[:90]))
    print("messages with exactly the same letters",eq,"of",N); [print(" ",*e) for e in ex]
    f=lambda t:" ".join("%02X"%c if isinstance(c,int) else "<"+" ".join("%02X"%d for d in c)+">" for c in t)
    for y,c in sorted(M.items(),key=lambda z:-sum(z[1].values()))[:75]: print("GBA",f(y),"=",[(f(x),k) for x,k in c.most_common(4)])
