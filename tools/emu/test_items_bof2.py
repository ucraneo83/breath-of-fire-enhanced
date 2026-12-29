"""BoF2: the items only the GBA has, used from the menu by buttons. usage: test_items_bof2.py use|look|battle <patched rom> <out dir>
  use  : E-Bean (+30, 990 -> 999, refused at 999), M-Bean (+30, 500 -> 511, refused at 511), Marlin (HP and poison), as numbers in the character's record
  look : pictures of the item list with the descriptions, for the eye
  battle : the demo battle, Item chosen by buttons: Marlin and MoonDrop must do the same"""
import sys,os,struct
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image
mode,rom,out=sys.argv[1:4]; M=dict(a='a',b='b',x='x',u='up',d='down',r='right',l='left'); BAG,REC=0x5060,0x51E0; S=[]
r=retro.Retro(retro.CORES['.sfc'],rom,out); r.skip_film=False; r.flat=False; r.run(2)
def keys(s):
    for k in s: r.run(60) if k=='.' else (r.press(M[k],5),r.run(35))
def shot(): r.frame_png(f"{out}/x.png"); S.append(Image.open(f"{out}/x.png").convert("RGB").copy())
def start(items): r.load_state(f"{out}/walk2.state"); r.run(5); r.poke(BAG,bytes(items)+bytes(16)); r.run(3)
def put(o,v): r.poke(REC+o,struct.pack("<H",v))
def get(o): return struct.unpack_from("<H",r.wram(),REC+o)[0]
def sheet(p,c=4): im=Image.new('RGB',(c*260,(len(S)+c-1)//c*228)); [im.paste(q,(i%c*260,i//c*228)) for i,q in enumerate(S)]; im.save(p)
bad=0
def check(n,ok,info): global bad; bad+=not ok; print(" ","ok  " if ok else "FAIL",n,info)
if mode=="use":
    for nm,it,o,rows in (("E-Bean",0x59,0x0A,((24,54,2),(990,999,2),(999,999,3))),("M-Bean",0x5A,0x0E,((8,38,2),(500,511,2),(511,511,3)))):
        for a,b,left in rows:
            start([it,3]); put(o,a); keys("bx.aaaaa"); n=r.wram()[BAG+1]; check(nm,get(o)==b and n==left,f"most {a} -> {get(o)} (expected {b}), left {n} of 3 (expected {left})"); shot()
    start([0x4F,3]); put(0x0A,200); put(0x08,5); w=r.wram()[REC+5]; r.poke(REC+5,[w|1]); keys("bx.aaaaa"); ref=(get(8),r.wram()[REC+5],r.wram()[BAG+1]); shot()
    start([0x06,3]); put(0x0A,200); put(0x08,5); r.poke(REC+5,[w|1]); keys("bx.aaaaa"); moon=(get(8),r.wram()[REC+5],r.wram()[BAG+1]); shot()
    check("Marlin as MoonDrop",ref==moon and ref[2]==2,f"HP, state, left: {ref} and {moon}")
    print("ITEMS","PASS" if not bad else "FAIL")
elif mode=="battle":
    r.run(4378); r.poke(BAG,bytes([0x4F,3])+bytes(14)); r.run(90); r.poke(0x50,[0]); r.run(40); r.save_state(f"{out}/item_battle.state"); T=[]        # $50 = 0: the demo's own input off
    for it in (0x4F,0x06):
        r.load_state(f"{out}/item_battle.state"); r.run(1); r.poke(BAG,[it,3]); r.poke(0x1048,[7,0]); r.run(40)
        for k in "dddaaaa": r.press(M[k],5); r.run(25)
        r.run(300); w=r.wram(); T.append((struct.unpack_from("<H",w,0x1048)[0],struct.unpack_from("<H",w,0x104A)[0],w[BAG+1])); shot()
    check("Marlin as MoonDrop in battle",T[0]==T[1] and T[0][0]==T[0][1] and T[0][2]==2,f"HP, most, left: {T[0]} and {T[1]}"); print("ITEMS BATTLE","PASS" if not bad else "FAIL")
else:
    start([0x59,3,0x5A,3,0x4F,3,0xB0,0x11,0xB1,0x11,0xB2,0x21]); keys("bx.aaa"); shot()
    for k in "rdlrd"[:5]: keys(k); shot()
sheet(f"{out}/items_{mode}.png")
