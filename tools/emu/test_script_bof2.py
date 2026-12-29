#!/usr/bin/env python3
# Breath of Fire II, GBA wording: the two new riddles take the right answer; a message without an end mark ends now.
#   test_script_bof2.py <original> <patched> <state> <out dir>     (state: build/t/newgame.state, where A opens a message)
import sys,os,ctypes
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import retro
from PIL import Image
orig,new,state,out=sys.argv[1:5]; bad=[]
def load(rom):
    b=bytearray(open(rom,"rb").read()); assert b[0x74BD:0x74C1]==bytes.fromhex("CFF2DDE2") and not any(b[0x2CFF00:0x2CFF20])
    assert b[0x7CB1:0x7CB5]==bytes.fromhex("CFF2DDE2")          # the second look-up, used for the reply to a choice
    b[0x74BD:0x74C1]=bytes.fromhex("2200FFEC"); b[0x7CB1:0x7CB5]=bytes.fromhex("2210FFEC")
    b[0x2CFF00:0x2CFF09]=bytes.fromhex("AFE8FF7ECFF2DDE26B")    # LDA $7EFFE8 / CMP $E2DDF2 / RTL: the asked message
    b[0x2CFF10:0x2CFF19]=bytes.fromhex("8FEAFF7ECFF2DDE26B")    # STA $7EFFEA / CMP $E2DDF2 / RTL: note the reply's number
    t=f"build/t/ts.sfc"; open(t,"wb").write(b); r=retro.Retro(retro.CORES[".sfc"],t,"build/t"); r.skip_film=False; r.flat=False; r.run(2); return r
def ask(r,n):
    r.load_state(state); p=ctypes.cast(r.lib.retro_get_memory_data(2),ctypes.POINTER(ctypes.c_uint8)); p[0xFFE8]=n&255; p[0xFFE9]=n>>8; p[0xFFEA]=p[0xFFEB]=0; return p
def last(p): return p[0xFFEA]|p[0xFFEB]<<8                  # the number of the reply
def pic(r,k): r.frame_png(f"{out}/{k}.png"); return Image.open(f"{out}/{k}.png").convert("RGB").crop((0,136,256,224))
r=load(new); P=[]
for n,pages,ways in ((3435,3,{"":0xD66,"down down":0xD67,"right":0xD66}),(3437,2,{"":0xD66,"down right":0xD67,"down down":0xD66})):
    for w,want in ways.items():
        p=ask(r,n)
        for _ in range(pages): r.press("a",4); r.run(260)
        for k in w.split(): r.press(k,5); r.run(20)
        P.append(pic(r,"ts")); r.press("a",4); r.run(200); P.append(pic(r,"ts")); g=last(p); ok=g==want; bad+=[] if ok else [(n,w)]
        print("  ok  " if ok else "  FAIL",n,"answer:",w or "first","->",{0xD66:"wrong",0xD67:"correct"}.get(g,hex(g)))
del r
s=Image.new("RGB",(4*260,3*92),(60,60,64)); [s.paste(q,(i%4*260,i//4*92)) for i,q in enumerate(P)]; s.save(f"{out}/ts_riddles.png")
print("RIDDLES","FAIL" if bad else "PASS")
