import sys,os
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,"tools/emu"); import retro
from PIL import Image
rom,num,keys,out=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4]
b=bytearray(open(rom,"rb").read()); b[0x3F64A:0x3F64F]=bytes([0xA2,0x4A,0x89,0x18,0x60]); b[0x78951]=3; b[0x78952]=num; open("build/t10/ws.sfc","wb").write(b)
r=retro.Retro(retro.CORES['.sfc'],"build/t10/ws.sfc","build/t10"); r.skip_film=False; r.flat=False; r.run(2); r.load_state("build/t10/newgame.state"); r.run(2)
for _ in range(60): r.press('a',5); r.run(20)
r.run(60); r.poke(0x504A,[0x50,0xC3,0]); r.poke(0x5060,bytes(16)); r.poke(0x5054,[0,1,2,3]); r.poke(0xE71,[0]); r.poke(0x1CA8,[0,2]); r.poke(0xC86,[2]); r.run(3); S=[]; w=r.wram(); [r.poke(0x51E0+64*i+0x16,x) for i,x in ((0,[0xB0,0x11]),(3,[0xB1,0x11]))]; r.poke(0x51E0+64+0x18,[0xB2,0x21]); r.poke(0x51E0+0x18,[0,0])
print("worn",[w[0x51E0+64*i+0x16:0x51E0+64*i+0x1E].hex(" ") for i in range(4)])
M=dict(a='a',b='b',u='up',d='down',l='left',r='right',x='x')
for k in keys:
    if k=='.': r.run(50)
    elif k=='*': r.frame_png("build/t10/x.png"); S.append(Image.open("build/t10/x.png").convert("RGB").copy())
    else: r.press(M[k],5); r.run(30)
c=4; im=Image.new("RGB",(c*260,(len(S)+c-1)//c*228),(80,80,80)); [im.paste(q.resize((256,224)),(i%c*260,i//c*228)) for i,q in enumerate(S)]; im.save(out)
w=r.wram(); print("mode",hex(w[0xC6]),"screen",w[0xC86],"area",hex(w[0xC99]))
