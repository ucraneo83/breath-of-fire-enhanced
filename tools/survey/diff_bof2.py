import sys, struct, collections, re
snes=open(sys.argv[1],'rb').read(); gba=open(sys.argv[2],'rb').read()
def dec(b): return ''.join(chr(c+25) if 65<=c+25<=122 else ('.' if c==0 else f'<{c:02x}>') for c in b)
u16=lambda b,o:struct.unpack_from('<H',b,o)[0]
print("== field diffs, enemies (GBA 0x193774) ==")
F=[('hp',8,2),('ap',10,2),('luck',12,1),('atk',13,2),('def',15,2),('agi',17,2),('ms',19,1),('exp',20,2),('zenny',22,2),('itemSet',24,1),('type',25,1),('drop',26,1),('ai',27,5)]
n=0
for i in range(200):
    s=snes[0x59000+i*32:][:32]; g=gba[0x193774+i*32:][:32]
    d=[(k,int.from_bytes(s[o:o+l],'little'),int.from_bytes(g[o:o+l],'little')) for k,o,l in F if s[o:o+l]!=g[o:o+l]]
    if d: n+=1; print(i,s[:8],dec(g[:8]),d)
print("enemies with changed numbers:",n)
print("sample names:",[(snes[0x59000+i*32:][:8],dec(gba[0x193774+i*32:][:8])) for i in range(6)])
print("\n== items (GBA 0x2846e8) ==")
pr=[];oth=[];nm=0
for i in range(256):
    s=snes[0x70000+i*16:][:16]; g=gba[0x2846e8+i*16:][:16]
    if u16(s,8)!=u16(g,8): pr.append((i,s[:8],dec(g[:8]),u16(s,8),u16(g,8)))
    if s[12:]!=g[12:]: oth.append((i,s[:8],s[12:].hex(),g[12:].hex()))
print("price diffs",len(pr),pr[:12]); print("effect diffs",len(oth),oth[:12]); print([dec(gba[0x2846e8+i*16:][:8]) for i in range(8)])
print("\n== spells (GBA 0x196b68) ==")
print([(snes[0x584F0+i*16:][:8],dec(gba[0x196b68+i*16:][:8]),snes[0x584F0+i*16+8],gba[0x196b68+i*16+8]) for i in range(84) if snes[0x584F0+i*16+8]!=gba[0x196b68+i*16+8] or snes[0x584F0+i*16+12:][:4]!=gba[0x196b68+i*16+12:][:4]])
print("\n== who points at each table (32-bit literals 0x08xxxxxx) ==")
lit=collections.defaultdict(list)
for o in range(0,len(gba)-3,4):
    v=struct.unpack_from('<I',gba,o)[0]
    if 0x08000000<=v<0x08400000: lit[v-0x08000000].append(o)
def refs(l,a,size):
    r=[(hex(t),[hex(x) for x in lit[t][:4]]) for t in sorted(lit) if a<=t<a+size]; print(f"{l:22} {a:#x}: {len(r)} targets",r[:5])
D=0x307190
for l,a,s in [('enemy native',0x193774,6400),('enemy bank5 copy',0x59000+D,6400),('exp',0x35da10,2352),('stat gain',0x35e340,3136),('formations',0x35ef80,1792),('zones',0x35c7f8,512),('drops',0x35bcd0,128),('chests',0x138dcc,160),('shops',0x18f738,246),('items',0x2846e8,4096),('spells native',0x196b68,1344),('spells bank5 copy',0x35f680,1344),('start of bank5 copy',0x50000+D,0x4b40)]: refs(l,a,s)
print("\n== how much of SNES bank 5 sits at that alignment ==")
for p in range(0x50000,0x60000,0x1000):
    a=snes[p:p+0x1000]; b=gba[p+D:p+D+0x1000]; print(hex(p),sum(x==y for x,y in zip(a,b))*100//4096,end='%  ')
print()
