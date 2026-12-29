"""Quick Save by buttons. usage: test_quicksave.py 1|2 <patched rom> <out dir>"""
import sys,os,struct
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image
g,rom,out=sys.argv[1:4]; M=dict(s='start',a='a',b='b',u='up',d='down',l='left',r='right',e='select',x='x')
u=lambda w,o:w[o]|w[o+1]<<8; bad=[]; Q=0x2000; G=g=="1"; N=0x500 if G else 0xAA0; SIG=b"QSAVBOF1" if G else b"QSAVBOF2"; V=0x1000 if G else 0x12C0; AREA=0xC8E if G else 0xC99; T=2100 if G else 1500
r=retro.Retro(retro.CORES[".sfc"],rom,out); r.skip_film=False; r.flat=False; r.run(2)
def keys(k):
    for c in k: r.run(60) if c=='.' else (r.press(M[c],5),r.run(35))
def shot(n): r.frame_png(f"{out}/{n}.png")
def check(n,ok,info=""): print(" ","ok  " if ok else "FAIL",n,info); bad.append(n) if not ok else None
def menu():
    if G: keys("e..arrrrrrr"); return           # SELECT, the row, to the eighth icon
    for _ in range(12):
        keys("bx."); w=r.wram()
        if w[0xC86]==3: r.run(60); return
    check("the menu opens",False,f"0C86={r.wram()[0xC86]}")
def reset(): r.lib.retro_reset(); r.skip_film=False; r.run(T); keys("s..")
place=lambda:(lambda w:(u(w,AREA),u(w,V+6),u(w,V+9)))(r.wram())
r.load_state(f"{out}/{"out1" if G else "walk2"}.state"); r.run(5); check("save memory is 32 KB",len(r.sram())==0x8000,hex(len(r.sram())))
keys("bbb"); r.held={retro.BUTTONS['b'],retro.BUTTONS['down']}; r.run(90); r.held={retro.BUTTONS['b'],retro.BUTTONS['left']}; r.run(70); r.held=set(); r.run(30); keys("bbbbb")
files=r.sram()[:0x2000]; r.poke(0x5020,[0x39,0x30,0]); p0=place()
menu(); keys("a." if G else "uua"); shot(f"qs{g}_no"); keys("a..."); check("No: nothing saved",r.sram()[Q+2:Q+10]!=SIG); shot(f"qs{g}_back"); w=r.wram()
keys("ala"); s=r.sram(); check("Yes: saved",s[Q+2:Q+10]==SIG); b0=s[Q+12:Q+12+N]; w=r.wram()
check("the block is the game's",b0==w[0x5000:0x5000+N]); check("the sum",sum(struct.unpack("<%dH"%(N//2+5),s[Q+2:Q+12+N]))&0xFFFF==u(s,Q)); check("the save files are untouched",s[:0x2000]==files)
keys("a"); r.run(T+400); r.frame_png(f"{out}/qs{g}_title.png"); quick=s
check("the game's mark is whole",r.wram()[0xFFF0:0xFFF8]==b"INITOK!!",str(r.wram()[0xFFF0:0xFFF8]))
r.lib.retro_reset(); r.skip_film=False; r.run(T+400); r.frame_png(f"{out}/qs{g}_boot.png"); A,B=[Image.open(f"{out}/qs{g}_{k}.png").convert("RGB").tobytes() for k in ("title","boot")]
same=sum((sum(A[i:i+3])>60)==(sum(B[i:i+3])>60) for i in range(0,len(A),3))/(len(A)//3); check("back at the title after saving",same>.97 and sum(map(bool,B))>5000,f"{same:.1%} of the shapes as after switching on")
def loaded(): return r.wram()[0x5000:0x5000+N]
reset(); keys("aaa...."); check("title, No: the Quick Save stays",r.sram()[Q+2:Q+10]==SIG); shot(f"qs{g}_menu"); r.run(30)
reset(); keys("aala......"); p1=place(); w=r.wram(); check("title, Yes: same place",p1==p0,f"{[hex(x) for x in p0]} {[hex(x) for x in p1]}"); check("gold",w[0x5020:0x5023]==bytes([0x39,0x30,0]))
d=[i for i in range(N) if loaded()[i]!=b0[i]]; print("       bytes of the block changed since:",len(d),[hex(0x5000+i) for i in d[:10]]); check("deleted after loading",r.sram()[Q+2:Q+10]!=SIG); shot(f"qs{g}_loaded")
r.held={retro.BUTTONS['up']}; r.run(40); r.held={retro.BUTTONS['right']}; r.run(40); r.held=set(); check("the hero walks",place()!=p1)
reset(); shot(f"qs{g}_none"); r.run(60)
S=r.lib.retro_get_memory_data(retro.MEM_SAVE_RAM); import ctypes as C
badq=bytearray(quick); badq[Q+500]^=1; C.memmove(S,bytes(badq),len(badq)); reset(); a=Image.open(f"{out}/qs{g}_none.png").tobytes(); shot(f"qs{g}_damaged"); check("a damaged one is not offered",Image.open(f"{out}/qs{g}_damaged.png").tobytes()==a)
check("title after No looks as without a Quick Save",Image.open(f"{out}/qs{g}_menu.png").tobytes()==a)
print("QUICK SAVE","PASS" if not bad else "FAIL "+str(bad))
