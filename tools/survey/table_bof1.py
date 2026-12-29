"""BoF1 monsters: 31 bytes each, GBA 0x2D1698; the SNES table by the same numbers; differences by byte position."""
import sys,struct,collections
s=open(sys.argv[1],'rb').read(); g=open(sys.argv[2],'rb').read(); T=0x2D1698; R=31
w=lambda o:struct.unpack_from('<I',g,o)[0]
dec=lambda b:''.join(chr(c+25) if 0x48<=c<=0x61 else chr(c+23) if 0x2A<=c<=0x43 else '_' if c==2 else '?' for c in b)
nm=lambda i:dec(g[w(0x14E47C+i*4)-0x08000000:][:8].split(b'\0')[0])
v=collections.Counter()
for i in range(1,128):
    r=g[T+i*R:T+i*R+R]
    for a,b in ((0,8),(8,17),(17,26),(20,31)):
        k=r[a:b]
        if len(set(k))<4: continue
        j=s.find(k)
        while j>=0: v[j-a-i*R]+=1; j=s.find(k,j+1)
B=v.most_common(3); print("SNES table base candidates",[(hex(b),n) for b,n in B]); B=B[0][0]
D=collections.Counter(); ch=[]
for i in range(128):
    a,b=s[B+i*R:B+i*R+R],g[T+i*R:T+i*R+R]; d=[k for k in range(R) if a[k]!=b[k]]
    for k in d: D[k]+=1
    if d: ch.append((i,nm(i),[(k,a[k],b[k]) for k in d]))
print("monsters that differ",len(ch),"by byte",sorted(D.items())); [print("  ",c) for c in ch[:40]]
print("samples:"); [print("  ",i,"%-9s"%nm(i),"SNES name bytes",s[B+i*R:B+i*R+8].hex(' '),"| hp",struct.unpack_from('<H',g,T+i*R+9)[0],"| rest",g[T+i*R+8:T+i*R+31].hex(' ')) for i in (1,5,8,9,11,20,60,100,126)]
