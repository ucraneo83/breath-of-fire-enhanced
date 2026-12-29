"""title pictures of one ROM: untouched run at the given frames, then START at 1500 and a few frames after it.
usage: title_shots.py <rom> <out.png> <frames,...> <start frame> <frames after,...>"""
import sys,os
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image,ImageDraw
rom,out,a,st,b=sys.argv[1:6]; S=[]
def go(fr,start=None):
    r=retro.Retro(retro.CORES['.sfc'],rom,os.path.dirname(out)); r.skip_film=False; r.flat=False
    for f in fr:
        if start and r.count<start<=f: r.run(start-r.count); r.press('start',6)
        r.run(max(0,f-r.count)); t=out+'.tmp.png'; r.frame_png(t); S.append((('START, ' if start and f>start else '')+f"frame {f}",Image.open(t).convert('RGB').copy())); os.remove(t)
go([int(x) for x in a.split(',')]); go([int(x) for x in b.split(',')],int(st))
C=4; im=Image.new('RGB',(C*520,(len(S)+C-1)//C*470),(30,30,34)); d=ImageDraw.Draw(im)
for i,(t,p) in enumerate(S): im.paste(p.resize((p.width*2,p.height*2),0),(i%C*520,i//C*470+18)); d.text((i%C*520+4,i//C*470+4),t,fill='white')
im.save(out); print(out,len(S))
