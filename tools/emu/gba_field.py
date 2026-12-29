"""Plays a new game of a GBA version to where the hero walks, keeps a state, and presses keys there (! = reset and wait for the title).
usage: gba_field.py <gba rom> <state> <out png> <frames of A> <keys>   (the state is made when it is not there)"""
import sys,os
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image,ImageDraw
rom,state,out,N,keys=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),"".join(sys.argv[5:]); M=dict(s='start',a='a',b='b',u='up',d='down',l='left',r='right',e='select',L='l',R='r')
r=retro.Retro(retro.CORES[".gba"],rom,"build/t",os.environ.get("GBA_BIOS_DIR",".")); r.skip_film=False; r.flat=False; S=[]
def shot(t): r.frame_png("build/t/g.png"); S.append((t,Image.open("build/t/g.png").convert("RGB").copy()))
def key(k): (r.lib.retro_reset(),r.run(1990)) if k=='!' else r.run(60) if k=='.' else (r.press(M[k],5),r.run(35))
if os.path.exists(state): r.run(2); r.load_state(state)
else:
    r.run(2000)
    for k in "s.aaaasab.ddda.": key(k)
    k=0
    while r.count<N:
        r.press('a',5); r.run(18); k+=1
        if k%40==0: shot(f"f{r.count}")
    r.run(60); r.save_state(state)
shot("start")
for k in keys: key(k); shot('reset, title' if k=='!' else k)
W,H=S[0][1].size; C=6; im=Image.new("RGB",(C*(W+4),((len(S)+C-1)//C)*(H+16)),(40,40,44)); d=ImageDraw.Draw(im)
for i,(t,p) in enumerate(S): im.paste(p,(i%C*(W+4),i//C*(H+16)+14)); d.text((i%C*(W+4)+2,i//C*(H+16)+1),t,fill="white")
im.save(out); print(out,len(S),"frame",r.count)
