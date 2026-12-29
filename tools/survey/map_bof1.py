"""Which stretches of the BoF1 SNES ROM survive byte for byte in the GBA ROM."""
import sys,collections,re
s=open(sys.argv[1],'rb').read(); g=open(sys.argv[2],'rb').read()
print("GBA title",g[0xA0:0xB2],"SNES title",s[0x7FC0:0x7FD5],s[0xFFC0:0xFFD5] if len(s)>0xFFD5 else '')
W=16; idx=collections.defaultdict(list)
for o in range(0,len(s)-W,W):
    w=s[o:o+W]
    if len(set(w))>=6: idx[w].append(o)
runs=[]; o=0
while o<len(g)-W:
    w=g[o:o+W]
    if w in idx:
        so=idx[w][0]; a=0
        while a<o and a<so and g[o-a-1]==s[so-a-1]: a+=1
        b=W
        while o+b<len(g) and so+b<len(s) and g[o+b]==s[so+b]: b+=1
        if a+b>=96: runs.append((so-a,o-a,a+b)); o+=b; continue
    o+=1
runs.sort(); m=[]
for r in runs:
    if m and r[0]-r[1]==m[-1][0]-m[-1][1] and r[0]-(m[-1][0]+m[-1][2])<256: m[-1]=(m[-1][0],m[-1][1],r[0]+r[2]-m[-1][0],m[-1][3]+r[2])
    else: m.append((*r,r[2]))
print("shared stretches",len(m),"bytes",sum(x[3] for x in m))
for so,go,l,e in m[:70]: print(f"SNES {so:#08x} -> GBA {go:#08x} len {l:6} same {e:6}")
print("\nSNES ascii words near stats:")
for w in (b'Slime',b'Herb',b'Ryu',b'Nina',b'Gloop',b'Antdt',b'Cure',b'Dirk'):
    f=lambda h:[hex(m.start()) for m in re.finditer(re.escape(w),h)][:5]; print(w,"SNES",f(s),"GBA",f(g))
