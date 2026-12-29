import sys,os,struct
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,"tools/emu"); import retro
from PIL import Image
ROM=open("build/bof1.sfc","rb").read(); f=lambda a:0x80000+a-0x8000; M=dict(a='a',b='b',u='up',d='down',l='left',r='right'); S=[]
def go(rom,keys,pic=True):
    open("build/t9/s1.sfc","wb").write(rom); r=retro.Retro(retro.CORES['.sfc'],"build/t9/s1.sfc","build/t9"); r.skip_film=False; r.flat=False; r.run(2); r.load_state("build/t9/out1.state"); r.run(2); r.poke(0x5020,[0x50,0xC3,0]); r.poke(0x500A,[0]); r.poke(0x5140,bytes([1,0x11,0,0x21])+bytes(20))
    for k in keys:
        if k=='.': r.run(50)
        elif k=='#':
            w=r.wram(); h=bytearray(w[0x1000:0x10A0]); W=((0x0001,0x0000),(0x1131,0x2100),(0x110F,0x2110),(0x1100,0x2110),(0x1107,0x2100))
            for i in range(5): h[0xE]=i; h[0x68:0x6A]=struct.pack("<H",W[i][0] if i else 0x1100); h[0x6C:0x6E]=struct.pack("<H",W[i][1] if i else 0x2100); r.poke(0x1000+0xA0*i,bytes(h))
        elif k=='*': r.frame_png("build/t9/x.png"); S.append(Image.open("build/t9/x.png").convert("RGB").copy())
        else: r.press(M[k],6); r.run(30)
    return r
r=go(ROM,"drrr.a.."); w=r.wram(); p=w[0x108C]|w[0x108D]<<8; rec=w[p+0x3E]|w[p+0x3F]<<8 if p<0x2000 else 0
print("person",hex(p),"record 90:%04X"%rec,ROM[f(rec):f(rec)+14].hex(" ") if rec>=0x8000 else ROM[0x80000+rec:0x80000+rec+14].hex(" "),"0C8A",w[0xC8A],"0E0E",w[0xE0E:0xE10].hex())
if len(sys.argv)>1 and rec>=0x8000:
    S.clear()
    KEYS=sys.argv[2].split("/")
    for kind,num in [tuple(map(int,x.split(":"))) for x in sys.argv[1].split(",")]:
        b=bytearray(ROM); o=f(rec); b[o+1]=b[o+1]&0xFC|1; b[o+7]=kind; b[o+8]=num; [go(bytes(b),"drrr."+k) for k in KEYS]; w=[0]*0xE10; w=bytes(0x1000); print(kind,num,"0C8A",w[0xC8A],"0E0E",w[0xE0E:0xE10].hex())
    if S: c=4; im=Image.new("RGB",(c*260,(len(S)+c-1)//c*228),(80,80,80)); [im.paste(q,(i%c*260,i//c*228)) for i,q in enumerate(S)]; im.save("build/t9/shop1.png")
