"""BoF2 balance: original against patched, on snes9x.
  rewards : the demo battle after the title; reads the enemies' EXP / zenny from work RAM
  newgame : plays into a new game (START, then A) and saves a sheet, to find a place to walk
usage: test_balance_bof2.py rewards|newgame <original rom> <patched rom> <out dir>"""
import sys,os,struct
os.environ.setdefault("FF4_SAVE_FILL","0xFF")
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image,ImageDraw
mode,orig,pat,out=sys.argv[1:5]; os.makedirs(out,exist_ok=True)
rom=open(orig,'rb').read(); T=[rom[0x59000+i*32:0x59000+i*32+32] for i in range(200)]
u16=lambda b,o:struct.unpack_from('<H',b,o)[0]
def boot(p):
    r=retro.Retro(retro.CORES['.sfc'],p,out); r.skip_film=False; r.flat=False; return r
def enemies(w):
    """work RAM records the loader at C0:E132 filled: +0E id, +5C luck, +5D type, +51/+52/+54 ai"""
    f=[]
    for b in range(0,0x2000-0x80):
        e=w[b+0x0E]
        if e>=200: continue
        t=T[e]
        if u16(t,20) and w[b+0x5C]==t[12] and w[b+0x5D]==t[25] and w[b+0x52]==t[27] and w[b+0x51]==t[28] and w[b+0x54]==t[29] and any(t[12:20]): f.append((b,e,u16(w,b+0x56),u16(w,b+0x58)))
    return f
if mode=='rewards':
    res={}
    for n,p in(('original',orig),('patched',pat)):
        r=boot(p); r.run(4380)
        for _ in range(30):
            r.run(10); f=enemies(r.wram())
            if f: break
        res[n]=f; print(n,"frame",r.count)
        for b,e,x,z in f: print(f"  record {b:#06x} enemy {e} {T[e][:8]} EXP {x} (table {u16(T[e],20)}) zenny {z} (table {u16(T[e],22)})")
    ok=res['original'] and len(res['original'])==len(res['patched']) and all(a[1]==b[1] and b[2]==2*a[2] and b[3]==3*a[3] and a[2]==u16(T[a[1]],20) for a,b in zip(res['original'],res['patched']))
    print("REWARDS","PASS" if ok else "FAIL")
else:
    r=boot(orig); shots=[]
    for s in range(150):
        for k in range(3):
            if r.count>780: r.press('start' if r.count<1000 else 'a',6); r.run(14)
            else: r.run(20)
        if s%5==4:
            p=f"{out}/n.png"; r.frame_png(p); w=r.wram(); shots.append((r.count,u16(w,0x0C99),w[0x0C9D],Image.open(p).convert('RGB').copy()))
    r.save_state(f"{out}/newgame.state"); W=6; sh=Image.new('RGB',(W*260,(len(shots)+W-1)//W*240)); d=ImageDraw.Draw(sh)
    for i,(c,a,m,im) in enumerate(shots): x,y=i%W*260,i//W*240; sh.paste(im,(x,y+14)); d.text((x,y),f"f{c} area {a:04x} mode {m}",fill='white')
    sh.save(f"{out}/newgame_sheet.png"); print("sheet",len(shots),"areas",sorted({hex(a) for _,a,_,_ in shots}))
