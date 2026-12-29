"""The option "Dash  normal / Auto" of both games, by buttons. usage: test_option.py 1|2 <patched rom> <out dir>
  menu : the byte $7E500B after each choice (bit 7 = Auto, bit 0 = the sound choice), and again after saving and loading
  walk : the four cases option x B, fastest frame of a walk (1 = walks, 2 = dashes)"""
import sys,os
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image
g,rom,out=sys.argv[1],sys.argv[2],sys.argv[3]; M=dict(s='start',a='a',b='b',u='up',d='down',l='left',r='right')
def boot(): r=retro.Retro(retro.CORES[".sfc"],rom,out); r.skip_film=False; r.flat=False; return r
def keys(r,k):
    for c in k: r.run(60) if c=='.' else (r.press(M[c],5),r.run(35))
opt=lambda r:r.wram()[0x500B]
r=boot(); r.run(2000 if g=='1' else 1500); st=0 if g=='1' else 1; mono=1-st      # the game's own byte: BoF1 stereo 0, BoF2 stereo 1
if g=='1': keys(r,"s.aaaaaaa."); toDash,toSound="dddd","uuu"
else: keys(r,"s.aas."); toDash,toSound="ddd","uu"
steps=[("start",""  ,st),("Auto",toDash+"ra",0x80|st),("then Mono",toSound+"ra",0x80|mono),("then Dash normal",("dddd" if g=='1' else "dd")+"la"[0 if g=='1' else 0:],mono)]
if g=='1': steps[3]=("then Dash normal","dddla",mono)
steps+=[("Auto again","ra",0x80|mono)]; bad=0
for n,k,want in steps:
    keys(r,k); v=opt(r); bad+=v!=want; print(f"  {n}: {v:02x} (expected {want:02x})")
r.frame_png(f"{out}/opt{g}.png")
if g=='2':              # End saves and goes back to the title menu: load it again
    keys(r,"da..."); r.poke(0x500B,[0x55]); keys(r,"aa......"); v=opt(r); bad+=v!=(0x80|mono); print(f"  saved, loaded: {v:02x} (expected {0x80|mono:02x})")
else:                   # B leaves the screen, the new file is written; then "Game Start" loads it
    keys(r,"b.."); s=r.sram(); f=[s[i+9] for i in range(0,len(s)-10) if s[i:i+8]==b"CAPCOM!!"]; r.poke(0x500B,[0x55]); keys(r,"a.a....."); v=opt(r)
    bad+=not f or set(f)!={0x80|mono} or v!=(0x80|mono); print("  in the save file:",[f"{x:02x}" for x in f],f"; loaded: {v:02x} (expected {0x80|mono:02x})")
print("MENU","PASS" if not bad else "FAIL")
r=boot(); r.run(2); P=(0x1006,0x1009) if g=='1' else (0x12C6,0x12C9); S="field1.state" if g=='1' else "newgame.state"; res={}
u=lambda w,o:w[o]|w[o+1]<<8
for o in (0,1):
    for b in (0,1):
        r.load_state(f"{out}/{S}"); r.run(2); r.poke(0x500B,[(0x80 if o else 0)|st]); top=0; w=r.wram(); p=(u(w,P[0]),u(w,P[1]))
        for f in range(420):
            d=("left","down","right","up")[f//105]; r.held={retro.BUTTONS[d]}|({retro.BUTTONS['b']} if b else set())
            if f%30==29 and g=='2': r.held={retro.BUTTONS['a']}
            r.run(1); w=r.wram(); q=(u(w,P[0]),u(w,P[1])); top=max(top,abs(q[0]-p[0])+abs(q[1]-p[1])); p=q
        r.held=set(); res[o,b]=top
print("  option, B -> speed",res); print("WALK","PASS" if res=={(0,0):1,(0,1):2,(1,0):2,(1,1):1} else "FAIL")
