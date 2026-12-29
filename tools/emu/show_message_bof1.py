#!/usr/bin/env python3
# Breath of Fire (I): shows any message of the script in the running game, page by page, when the hero talks to somebody.
#   show_message_bof1.py <rom> <state> <out.png> <keys before> <number> [number ...]
# A test copy of the ROM asks work RAM $7EFFE8 which message comes; the ROM itself is not changed.
import sys,os,ctypes
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import retro
from PIL import Image
rom,state,out,pre=sys.argv[1:5]; ids=[int(x,0) for x in sys.argv[5:]]; M=dict(u="up",d="down",l="left",r="right",a="a")
b=bytearray(open(rom,"rb").read()); b+=bytes(0x200000-len(b)); assert b[0x35B9:0x35BD]==bytes.fromhex("AA20D0B4") and not any(b[0x1FFF00:0x1FFF10])
b[0x35B9:0x35BD]=bytes.fromhex("2200FFBF"); b[0x1FFF00:0x1FFF06]=bytes.fromhex("AFE8FF7EAA6B")    # JSL $BFFF00: LDA $7EFFE8 / TAX / RTL
if os.path.exists(out): os.remove(out)                       # never an old picture
t="build/t/show1.sfc"; open(t,"wb").write(b)
r=retro.Retro(retro.CORES[".sfc"],t,"build/t"); r.skip_film=False; r.flat=False; r.run(2)
p=ctypes.cast(r.lib.retro_get_memory_data(2),ctypes.POINTER(ctypes.c_uint8))
def pic(): r.frame_png("build/t/g1.png"); return Image.open("build/t/g1.png").convert("RGB").copy()
P=[]; C=int(os.environ.get("COLS","6")); box=tuple(map(int,os.environ.get("BOX","0,0,256,224").split(",")))
WAIT=int(os.environ.get("WAIT","110")); r.load_state(state); p[0x500A]=0        # fast text
for k in pre:                                                 # walk there once
    if k!=".": r.press(M[k],6)
    r.run(30)
r.save_state("build/t/show1.state")
for n in ids:
    r.load_state("build/t/show1.state"); p[0xFFE8]=n&255; p[0xFFE9]=n>>8; last=None; row=[]; r.press("a",6); r.run(WAIT)
    for k in range(int(os.environ.get("PAGES","5"))):
        q=pic().crop(box)
        if q.tobytes()!=last: row.append(q)
        elif len(row)>1: break
        last=q.tobytes(); r.press("a",4); r.run(WAIT)
    P+=[(n,row[i:i+C]) for i in range(0,len(row),C)]
w,h=box[2]-box[0]+4,box[3]-box[1]+4; s=Image.new("RGB",(max(len(x) for _,x in P)*w,len(P)*h),(60,60,64))
for j,(n,x) in enumerate(P):
    for i,q in enumerate(x): s.paste(q,(i*w,j*h))
s.save(out); print(out,[(n,len(x)) for n,x in P])
