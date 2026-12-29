#!/usr/bin/env python3
"""Breath of Fire (I): every table the SNES code reads with a long indexed load: is the same data in the GBA ROM?"""
import re,collections
S=open("roms/bof1/snes/Breath of Fire (USA).sfc","rb").read(); G=open("roms/bof1/gba/Breath of Fire (USA).gba","rb").read(); so=lambda o:"%02X:%04X"%(0x80|o>>15,0x8000|o&0x7FFF)
T=collections.defaultdict(list)
for m in re.finditer(rb"[\xBF\xDF\x3F\x7F](..)([\x80-\xAF])",S[:0xA0000],re.S):
    a=int.from_bytes(m[1],"little"); b=m[2][0]
    if a>=0x8000: T[(b&0x7F)<<15|a&0x7FFF].append(m.start())
import numpy as np
g=np.frombuffer(G,np.uint8).astype(np.uint64); w=np.zeros(len(g)-7,np.uint64)
for k in range(8): w|=g[k:len(g)-7+k]<<np.uint64(8*k)
want={}                                          # 8 bytes at several places near the start of each table
for t in T:
    for d in (0,1,2,3,4,6,8,12,16,24,32):
        k=S[t+d:t+d+8]
        if len(k)==8 and len(set(k))>=4: want.setdefault(int.from_bytes(k,"little"),[]).append(t)
keys=np.array(sorted(want),np.uint64); there=np.isin(keys,w); found={t for k,x in zip(keys,there) if x for t in want[int(k)]}
ok=len(found); no=[(t,u) for t,u in sorted(T.items()) if t not in found]
print("tables",len(T),"found",ok,"not found",len(no))
CODE={0,2,3,4,5,6,7,0x0A,0x10,0x14}; DATA={1,0x0A,0x0B,0x0C,0x0D,0x0E,0x0F,0x10,0x14,0x27}     # banks with program, banks with tables
no=[(t,[x for x in u if x>>15 in CODE]) for t,u in no if t>>15 in DATA]; no=[x for x in no if x[1]]; print("not found, read by real code:",len(no))
for t,u in no:
    if len(u)>=1 and t>>15 not in(2,) : print(so(t),"used by",[so(x) for x in u][:3],S[t:t+16].hex(" "))
