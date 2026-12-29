import sys,os
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,"tools/emu"); import retro
from PIL import Image
S=[]; r=retro.Retro(retro.CORES['.sfc'],"build/bof2.sfc","build/t10"); r.skip_film=False; r.flat=False
def shot(): r.frame_png("build/t10/x.png"); S.append(Image.open("build/t10/x.png").convert("RGB").copy())
r.run(2500); r.press('start',6); r.run(600); seen=0; T=[]
for f in range(400):
    r.run(6); s=r.wram()[8]
    if s==0x1A and not seen: seen=1
    if s==0x1B and len(T)<4: T.append(s); r.run((8,14,30,90)[len(T)-1]); shot(); last=r.count
    if len(T)==4: break
    if not seen and f%10==0: r.press('start',6)
v=bytes(r.vram()); print("step",hex(r.wram()[8]),"frame",r.count,"map/tiles 210B",hex(r.wram()[0xF]),"10,11",hex(r.wram()[0x10]),hex(r.wram()[0x11])); g=[]
for i in range(0,0x8000,0x100):
    if any(v[2*i:2*i+512]): g.append("%04X"%i)
print("used pages",g[0],"..",g[-1],"missing",[ "%04X"%i for i in range(0,0x8000,0x100) if "%04X"%i not in g])
r.press('start',6); r.run(10); shot(); r.run(25); shot(); r.run(300); shot(); r.run(200); shot()
c=4; im=Image.new("RGB",(c*260,2*228),(80,80,80)); [im.paste(q.resize((256,224)),(i%c*260,i//c*228)) for i,q in enumerate(S)]; im.save("build/t10/title.png")
