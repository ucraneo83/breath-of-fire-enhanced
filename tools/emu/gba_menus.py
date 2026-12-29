"""Pictures of a GBA version's title menus and options. usage: gba_menus.py <gba rom> <out png> <first START frame> <keys...>
keys: one per picture: s=START a b u d l r, '.'=wait; each waits 50 frames"""
import sys,os
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image,ImageDraw
rom,out,st,keys=sys.argv[1],sys.argv[2],int(sys.argv[3]),"".join(sys.argv[4:]); M=dict(s='start',a='a',b='b',u='up',d='down',l='left',r='right',e='select')
r=retro.Retro(retro.CORES[".gba"],rom,"build/t",os.environ.get("GBA_BIOS_DIR",".")); r.skip_film=False; r.flat=False; S=[]
def shot(t): r.frame_png("build/t/g.png"); S.append((t,Image.open("build/t/g.png").convert("RGB").copy()))
r.run(st); shot(f"f{r.count}")
for k in keys:
    if k=='.': r.run(60)
    else: r.press(M[k],5); r.run(50)
    shot(f"{k} f{r.count}")
W,H=S[0][1].size; C=6; im=Image.new("RGB",(C*(W+4),((len(S)+C-1)//C)*(H+16)),(40,40,44)); d=ImageDraw.Draw(im)
for i,(t,p) in enumerate(S): im.paste(p,(i%C*(W+4),i//C*(H+16)+14)); d.text((i%C*(W+4)+2,i//C*(H+16)+1),t,fill="white")
im.save(out); print(out,len(S))
