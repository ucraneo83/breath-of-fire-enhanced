import sys,re,struct
sys.path.insert(0,"tools/survey"); import flags_bof2 as F
S,R=F.S,F.R; miss={}
fam=sorted(set(R.values()))
for f in fam:
    a={k[2] for k in F.A if k[:2]==f}; b={k[2]:v for k,v in F.B.items() if k[:2]==f}
    for k in b:
        if k not in a: miss[f+(k,)]=b[k]
def goes(o,depth=3):
    """the flag routine the code at file offset o reaches without changing A"""
    for _ in range(14):
        c=S[o]; b=o&0x3F0000
        if c in(0x22,0x5C):
            t=S[o+1]|S[o+2]<<8
            if S[o+3]==0xC0 and t in R: return R[t]
            return None
        if b==0 and c in(0x20,0x4C) and (S[o+1]|S[o+2]<<8) in R: return R[S[o+1]|S[o+2]<<8]
        if c in(0x20,0x4C) and depth: return goes(b|S[o+1]|S[o+2]<<8,depth-1)
        if c==0x80: o=b|((o+2+(S[o+1]-256 if S[o+1]>127 else S[o+1]))&0xFFFF); continue
        if c in(0x82,): d=S[o+1]|S[o+2]<<8; o=b|((o+3+d)&0xFFFF); continue
        L={0xDA:1,0x5A:1,0x08:1,0xA2:3,0xA0:3,0xE2:2,0x48:1,0x8E:3,0x8C:3,0x9C:3,0x64:2,0xE6:2,0xEE:3,0x18:1,0x38:1,0x85:2,0x8D:3}.get(c)
        if not L: return None
        o+=L
    return None
hit={}
for bk in range(48):
    for m in re.finditer(rb"\xA9(.)",S[bk<<16:(bk+1)<<16],re.S):
        o=(bk<<16)+m.start(); g=goes(o+2) if o+16<len(S) else None
        if g and g+(m[1][0],) in miss: hit.setdefault(g+(m[1][0],),[]).append("%02X:%04X"%(0xC0+bk,o&0xFFFF))
for k,v in sorted(miss.items()):
    print("%04X %-5s %02X"%k,"SNES",hit.get(k,"-")[:2] if k in hit else "-","| GBA",v[:3]) if k not in hit or "-v" in sys.argv else None
print("explained",len(hit),"of",len(miss))
