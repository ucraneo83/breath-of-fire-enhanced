"""BoF2 demo battle on SNES and GBA: pictures and memory of the battle window at several moments.
usage: battle_dump_bof2.py <snes rom> <gba rom> <out dir>"""
import sys,os
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image,ImageDraw
snes,gba,out=sys.argv[1:4]; os.makedirs(out,exist_ok=True); S=[]
def shot(r,n): p=f"{out}/{n}.png"; r.frame_png(p); S.append((n,Image.open(p).convert("RGB").copy()))
r=retro.Retro(retro.CORES['.sfc'],snes,out); r.skip_film=False; r.flat=False
for f in (4500,4620,4800,4920,5040,5200):
    r.run(f-r.count); shot(r,f"snes_{f}")
    if f in(4500,4800): open(f"{out}/snes_{f}.vram","wb").write(r.vram()); open(f"{out}/snes_{f}.wram","wb").write(r.wram())
r=retro.Retro(retro.CORES['.gba'],gba,out,os.environ.get("GBA_BIOS_DIR","."))
print("GBA memory seen:",[(hex(a),hex(n)) for a,n,_ in r.regions])
for f in (4980,5040,5160,5280,5400,5640):
    r.run(f-r.count); shot(r,f"gba_{f}")
    if f in(4980,5280):
        for n,a,l in (("pal",0x05000000,0x400),("vram",0x06000000,0x18000),("oam",0x07000000,0x400),("ewram",0x02000000,0x40000),("iwram",0x03000000,0x8000)):
            try: open(f"{out}/gba_{f}.{n}","wb").write(r.read(a,l))
            except ValueError as e: print(n,e)
im=Image.new("RGB",(6*260,2*242),(30,30,34)); d=ImageDraw.Draw(im)
for i,(n,p) in enumerate(S): im.paste(p,(i%6*260,i//6*242+14)); d.text((i%6*260+2,i//6*242+1),n,fill="white")
im.save(f"{out}/sheet.png"); print("sheet",len(S))
