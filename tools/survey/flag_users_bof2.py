import sys,struct
s=open(sys.argv[1],'rb').read(); g=open(sys.argv[2],'rb').read()
h=lambda o:struct.unpack_from('<H',g,o)[0]
# halfword at 0x02006820+0x6C8: "movs rX,#217 ; lsls rX,rX,#3"
users=[]
for o in range(0,0xC0000,2):
    a=h(o)
    if a&0xF8FF==0x20D9:
        r=(a>>8)&7
        if any(h(o+k)==(0x00C0|(r<<3)|r) for k in (2,4,6)): users.append(o)
print("reads/writes of the halfword:",len(users))
def fn(o):
    while o>0 and h(o)&0xFE00!=0xB400: o-=2
    return o
for o in users:
    win=[h(o+k) for k in range(-16,40,2)]
    masks=[]
    for i,v in enumerate(win[:-1]):
        for j in (1,2,3):
            if i+j<len(win) and v&0xF800==0x2000:
                r=(v>>8)&7; w=win[i+j]
                if w&0xF800==0 and (w&7)==r and ((w>>3)&7)==r and (w>>6)&31 and v&255!=217: masks.append(hex((v&255)<<((w>>6)&31)))
    stores=any(w&0xF800==0x8000 for w in win[8:]); print(hex(0x08000000+o),"fn",hex(0x08000000+fn(o)),"masks",sorted(set(masks)),"STORE" if stores else "")
print("\nencounter chance table: SNES 0x19DE6 vs GBA 0x1311AC")
a=s[0x19DE6:0x19DE6+72]; b=g[0x1311AC:0x1311AC+72]
print("identical",a==b); print(a.hex(' ',8)); print(b.hex(' ',8))
