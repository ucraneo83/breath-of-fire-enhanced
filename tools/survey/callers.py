"""callers.py <gba rom> <thumb address>...: who calls it (bl) or holds its address"""
import sys,struct
g=open(sys.argv[1],'rb').read(); h=struct.unpack('<%dH'%(0xA8000//2),g[:0xA8000]); c={}
for i in range(len(h)-1):
    x,y=h[i],h[i+1]
    if x&0xF800==0xF000 and y&0xF800==0xF800:
        d=((x&0x7FF)<<12|(y&0x7FF)<<1); d-=(1<<23) if d&(1<<22) else 0; c.setdefault(0x8000000+2*i+4+d,[]).append(0x8000000+2*i)
def start(a):
    o=(a-0x8000000)//2
    while o>0 and h[o]&0xFF00!=0xB500: o-=1
    return 0x8000000+2*o
for t in sys.argv[2:]:
    t=int(t,16); p=struct.pack('<I',t|1); r=[]; i=g.find(p)
    while i>=0 and len(r)<8: r.append(hex(0x8000000+i)); i=g.find(p,i+1)
    print(hex(t),'called at',[(hex(x),'in',hex(start(x))) for x in c.get(t,[])],'address held at',r)
