#!/usr/bin/env python3
# Breath of Fire II: shows any message of the script in the running game, page by page.
#   show_message_bof2.py <rom> <state> <out.png> <number> [number ...]
# A test copy of the ROM asks work RAM $7EFFE8 which message comes next; the ROM itself is not changed.
import sys,os,ctypes
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import retro
from PIL import Image
rom,state,out=sys.argv[1:4]; ids=[int(x,0) for x in sys.argv[4:]]
b=bytearray(open(rom,"rb").read()); assert b[0x74BD:0x74C1]==bytes.fromhex("CFF2DDE2") and not any(b[0x2CFF00:0x2CFF20])
b[0x74BD:0x74C1]=bytes.fromhex("2200FFEC")                      # JSL $ECFF00
b[0x2CFF00:0x2CFF09]=bytes.fromhex("AFE8FF7ECFF2DDE26B")        # LDA $7EFFE8 / CMP $E2DDF2 / RTL
t="build/t/show.sfc"; open(t,"wb").write(b)
r=retro.Retro(retro.CORES[".sfc"],t,"build/t"); r.skip_film=False; r.flat=False; r.run(2)
p=ctypes.cast(r.lib.retro_get_memory_data(retro.MEM_RAM if hasattr(retro,"MEM_RAM") else 2),ctypes.POINTER(ctypes.c_uint8))
def pic(): r.frame_png("build/t/g.png"); return Image.open("build/t/g.png").convert("RGB").copy()
P=[]
for n in ids:
    r.load_state(state); p[0xFFE8]=n&255; p[0xFFE9]=n>>8; last=None; row=[]
    for k in range(int(os.environ.get("PAGES","6"))):
        r.press("a",4); r.run(int(os.environ.get("WAIT","150"))); q=pic()
        if last is None or q.tobytes()!=last: row.append(q)
        elif len(row)>1: break
        last=q.tobytes()
    P.append((n,row))
C=int(os.environ.get('COLS','6')); P=[(n,[q.crop((0,136,256,224)) for q in x[i:i+C]]) for n,x in P for i in range(0,len(x),C)]   # only the text window
w=max(len(x) for _,x in P); s=Image.new("RGB",(w*260,len(P)*92),(60,60,64))
for j,(n,x) in enumerate(P):
    for i,q in enumerate(x): s.paste(q,(i*260,j*92))
s.save(out); print(out,[(n,len(x)) for n,x in P])
