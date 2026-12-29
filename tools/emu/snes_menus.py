"""Pictures of an SNES version while keys are pressed. usage: snes_menus.py <rom> <state or -> <out png> <start frame> <keys>  (as gba_menus.py; x y too)"""
import sys,os
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image,ImageDraw
rom,state,out,st,keys=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),"".join(sys.argv[5:]); M=dict(s='start',a='a',b='b',u='up',d='down',l='left',r='right',e='select',x='x',y='y')
b=bytearray(open(rom,'rb').read()); n=0x200000 if len(b)<=0x200000 else len(b); b+=bytes(n-len(b)); open("build/t/m.sfc","wb").write(b)
r=retro.Retro(retro.CORES[".sfc"],"build/t/m.sfc","build/t"); r.skip_film=False; r.flat=False; S=[]
def shot(t): r.frame_png("build/t/g.png"); S.append((t,Image.open("build/t/g.png").convert("RGB").copy()))
if state!='-': r.run(2); r.load_state(state)
r.run(st); shot(f"f{r.count}")
for k in keys:
    if k=='.': r.run(60)
    elif k=='!': r.lib.retro_reset(); r.skip_film=False; r.run(1500 if len(b)>0x200000 else 2000)      # reset, title
    else: r.press(M[k],5); r.run(35)
    shot(k)
W,H=S[0][1].size; C=6; im=Image.new("RGB",(C*(W+4),((len(S)+C-1)//C)*(H+16)),(40,40,44)); d=ImageDraw.Draw(im)
for i,(t,p) in enumerate(S): im.paste(p,(i%C*(W+4),i//C*(H+16)+14)); d.text((i%C*(W+4)+2,i//C*(H+16)+1),t,fill="white")
im.save(out); print(out,len(S))
