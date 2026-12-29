"""Pictures of the BoF2 demo battle with one or four party members.
usage: window_bof2.py <rom> <out.png> <members 1-4> <first frame> <step> <count> [poke addr=val,... after the battle loads]"""
import sys,os,struct
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image,ImageDraw
rom,out=sys.argv[1:3]; m,f0,st,n=map(int,sys.argv[3:7]); pk=[tuple(int(v,16) for v in p.split('=')) for p in (sys.argv[7].split(',') if len(sys.argv)>7 else [])]
r=retro.Retro(retro.CORES['.sfc'],rom,os.path.dirname(out)); r.skip_film=False; r.flat=False; r.run(4380); S=[]
while r.count<f0 or len(S)<n:
    if r.count<4432 and m>1:
        for s in range(1,m): r.poke(0x1000+s*0xA0,[0x81])
    r.run(1)
    if r.count==4450:
        for a,v in pk: r.poke(a,[v])
    if r.count>=f0 and (r.count-f0)%st==0: r.frame_png(out+'.t.png'); S.append((r.count,Image.open(out+'.t.png').convert('RGB').copy()))
os.remove(out+'.t.png'); C=3; w,h=S[0][1].size; im=Image.new('RGB',(C*(w*2+8),(n+C-1)//C*(h*2+22)),(30,30,34)); d=ImageDraw.Draw(im)
for i,(c,p) in enumerate(S): x,y=i%C*(w*2+8),i//C*(h*2+22); im.paste(p.resize((w*2,h*2),0),(x,y+18)); d.text((x+4,y+3),f"frame {c}",fill='white')
im.save(out); w=r.wram(); print("members active",[w[0x1000+s*0xA0] for s in range(4)],"count",w[0xF22]//2,"names",[bytes(w[0x1040+s*0xA0:0x1044+s*0xA0]) for s in range(4)])
