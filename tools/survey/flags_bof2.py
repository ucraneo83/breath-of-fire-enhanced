#!/usr/bin/env python3
"""flags_bof2.py: Breath of Fire II, every test, set and clear of an event flag with a fixed number, SNES against GBA. SNES flag tables at 7E:55xx-56xx = GBA 0x02006820 + (address - 504C)."""
import glob,struct,re,collections,bisect
S=open("roms/bof2/snes/Breath of Fire II (USA).sfc","rb").read(); G=open(glob.glob("roms/bof2/gba/*.gba")[0],"rb").read(); n=0xBA800//2; H=struct.unpack("<%dH"%n,G[:2*n])
# the SNES routines: PHX PHY PHP JSR 5E9B, then AND = test, ORA = set, EOR FF + AND = clear
R={}
for m in re.finditer(rb"\xDA\x5A\x08\x20\x9B\x5E(\x49\xFF)?([\x3F\x1F])(..)\x7E",S[0x5E00:0x6400],re.S):
    R[0x5E00+m.start()]=(struct.unpack("<H",m[3])[0],"clear" if m[1] else "test" if m[2]==b"\x3F" else "set")
A=collections.defaultdict(list); open_s=collections.Counter()
for t,k in R.items():
    pats=[(bytes([0x22,t&255,t>>8,0xC0]),0,len(S)),(bytes([0x5C,t&255,t>>8,0xC0]),0,len(S)),(bytes([0x20,t&255,t>>8]),0,0x10000),(bytes([0x4C,t&255,t>>8]),0,0x10000)]
    for p,lo,hi in pats:
        for m in re.finditer(re.escape(p),S[lo:hi]):
            o=lo+m.start(); w=S[o-2:o]
            if w[0]==0xA9: A[k+(w[1],)].append("%02X:%04X"%(0xC0+(o>>16),o&0xFFFF))
            else: open_s[k]+=1
# the GBA's: every routine between 0x21800 and 0x22000 that names one of the tables
C=collections.defaultdict(list)
for i in range(n-1):
    x,y=H[i],H[i+1]
    if x&0xF800==0xF000 and y&0xF800==0xF800:
        d=((x&0x7FF)<<12|(y&0x7FF)<<1); d-=(1<<23) if d&(1<<22) else 0; C[2*i+4+d].append(i)
T=sorted(t for t in C if 0x21700<=t<0x22100); Q={}; tabs={a-0x504C for a,_ in R.values()}
for a,b in zip(T,T[1:]+[0x22100]):
    e=next((k for k in range(a//2,b//2) if H[k]==0x4770 or H[k]>>8==0xBD or H[k]&0xFF87==0x4700),b//2)
    # the routine may go on after its first return; look at all of it up to the next one called
    li=set(); ops=set()
    for k in range(a//2,b//2):
        h=H[k]
        if h>>11==9: li.add(struct.unpack_from("<I",G,((2*k+4)&~3)+(h&255)*4)[0])
        if h>>11==4 and H[k+1]>>11==0: li.add((h&255)<<(H[k+1]>>6&31))
        if h>>6==0x10C: ops.add("set")
        if h>>6==0x10E: ops.add("clear")
    q=li&tabs|{v-0x02006820 for v in li if v-0x02006820 in tabs}
    if len(q)==1: Q[a]=(q.pop()+0x504C,"set" if "set" in ops and "clear" not in ops else "clear" if "clear" in ops else "test")
B=collections.defaultdict(list); open_g=collections.Counter()
for t,k in Q.items():
    for i in C[t]:
        v=None; r=[None]*8
        for j in range(max(0,i-10),i):
            h=H[j]
            if h>>11==4: r[h>>8&7]=h&255
            elif h>>11==6 and r[h>>8&7] is not None: r[h>>8&7]+=h&255
            elif h>>6==0x70: r[h&7]=r[h>>3&7]
            elif h>>11==0x1F or h>>8==0xB5: r=[None]*8
            elif h>>11 in(9,0xD,0xF,0x11) : r[h>>8&7 if h>>11==9 else h&7]=None
        if r[0] is None: open_g[k]+=1
        else: B[k+(r[0]&255,)].append("%08X"%(0x08000000+2*i))
if __name__=="__main__":
    print("routines SNES",len(R),"GBA",len(Q)); fam=sorted(set(R.values()))
    for f in fam:
        a={k[2]:v for k,v in A.items() if k[:2]==f}; b={k[2]:v for k,v in B.items() if k[:2]==f}
        print("%04X %-5s SNES %d places %d flags (+%d computed) | GBA %d places %d flags (+%d)"%(f[0],f[1],sum(map(len,a.values())),len(a),open_s[f],sum(map(len,b.values())),len(b),open_g[f]),"" if f in Q.values() else "<- routine not found on the GBA")
        if f in Q.values():
            x={"%02X"%k:a[k][:2] for k in sorted(set(a)-set(b))}; y={"%02X"%k:b[k][:2] for k in sorted(set(b)-set(a))}
            if x: print("    only SNES",x)
            if y: print("    only GBA ",y)
