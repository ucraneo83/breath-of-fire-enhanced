"""Makes build/saveicon_bof1.asm (our icon, 16 x 16, in the colours of the game's END icon) and build/quicktext_bof1.asm."""
A,K=10,7; g=[[A]*16 for _ in range(16)]
for x,y in ((0,0),(15,0),(0,15),(15,15)): g[y][x]=K
for y in range(3,12):
    for x in range(16): g[y][x]=K
F=dict(S="111 100 100 111 001 001 111",A="010 101 101 111 101 101 101",V="101 101 101 101 101 101 010",E="111 100 100 110 100 100 111"); shade=[14,13,12,12,12,13,14]
for i,c in enumerate("SAVE"):
    for y,r in enumerate(F[c].split()):
        for x,b in enumerate(r):
            if b=='1': g[4+y][1+i*4+x]=shade[y]
def tile(cx,cy):
    d=bytearray(32)
    for y in range(8):
        for x in range(8):
            v=g[cy*8+y][cx*8+x]
            for b in range(4): d[(2*y if b<2 else 16+2*y)+(b&1)]|=((v>>b)&1)<<(7-x)
    return d
data=b"".join(tile(x,y) for y in (0,1) for x in (0,1))
open("build/saveicon_bof1.asm","w").write("IconData:\n"+"".join("    db "+",".join("$%02X"%c for c in data[i:i+16])+"\n" for i in range(0,128,16)))
def enc(t):
    o=[]
    for c in t:
        o.append(ord(c)-0x61+0x81 if c.islower() else ord(c)-0x41+0xC1 if c.isupper() else {" ":0x7F,"\n":0x2F,".":0x2C,":":0x27}.get(c,ord(c)))
    return o
Y="\n\n\2\3Yes\2\5No"; T=dict(TxtQSave="Make a Quick Save now?\n"+Y,TxtQOver="Replace the Quick Save\nyou made before?"+Y,TxtQDone="Your Quick Save is ready.\nYou may stop here.",
 TxtQExists="You have a Quick Save\nto go on from.",TxtQDeletes="It works only once:\ngoing on from it\nerases it.",TxtQStart="Go on from your\nQuick Save?"+Y)      # our own words
open("build/quicktext_bof1.asm","w").write("".join(f"{n}:\n    db $20 : dw $0486\n    db "+",".join("$%02X"%c for c in enc(t))+",$00\n" for n,t in T.items()))
print("icon and texts written")
