"""Opening of one ROM, no buttons pressed: a contact sheet and the frames where the picture settles.
usage: intro_shots.py <retro.py dir> <rom> <out prefix> [seconds]"""
import sys,os
os.environ.setdefault("FF4_SAVE_FILL","0xFF")        # retro.py is from our FF4 project: an empty save
sys.path.insert(0,sys.argv[1]); import retro
from PIL import Image
rom,out=sys.argv[2],sys.argv[3]; secs=int(sys.argv[4]) if len(sys.argv)>4 else 90
os.makedirs(os.path.dirname(out),exist_ok=True)
core=retro.CORES[os.path.splitext(rom)[1]]; sysdir=os.environ.get("GBA_BIOS_DIR",".")  # GBA BIOS
r=retro.Retro(core,rom,os.path.dirname(out),sysdir if rom.endswith(".gba") else None)
r.skip_film=False; r.flat=False                     # no START press, true colours
shots=[]
for t in range(secs):                       # one picture a second
    r.run(60); p=f"{out}_tmp.png"; r.frame_png(p); im=Image.open(p).convert('RGB').copy()
    if im.getextrema()==((0,0),)*3: continue
    if shots and sum(abs(a-b) for a,b in zip(im.resize((16,16)).tobytes(),shots[-1][1].resize((16,16)).tobytes()))<2500: continue
    shots.append((t+1,im))
os.remove(f"{out}_tmp.png")
from PIL import ImageDraw
w,h=max(i.width for _,i in shots),max(i.height for _,i in shots); cols=6; rows=(len(shots)+cols-1)//cols
sheet=Image.new('RGB',(cols*(w+4),rows*(h+16)),(40,40,40)); d=ImageDraw.Draw(sheet)
for n,(t,im) in enumerate(shots): x,y=(n%cols)*(w+4),(n//cols)*(h+16); sheet.paste(im,(x,y+12)); d.text((x+2,y),f"{t}s",fill=(255,255,255)); im.save(f"{out}_{t:03d}.png")
sheet.save(f"{out}_sheet.png"); print(out,"pictures",len(shots),[t for t,_ in shots])
