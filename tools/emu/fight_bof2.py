"""A real battle played by buttons: the demo battle with four members (Bow, Katt, Rand, Nina), the demo's own input switched off.
usage: fight_bof2.py <rom> <out.png> <keys> <step> <count> [poke addr=val,...]     (EVERY, FIRST, COLS, MEMBERS in the environment)
keys: one letter a step: a b x y u d l r s . (nothing); the last one repeats"""
import sys,os,struct
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image,ImageDraw
rom,out,keys=sys.argv[1:4]; step,cnt=int(sys.argv[4]),int(sys.argv[5]); every=int(os.environ.get('EVERY','1')); first=int(os.environ.get('FIRST','0'))
pk=[tuple(int(v,16) for v in p.split('=')) for p in (sys.argv[6].split(',') if len(sys.argv)>6 and sys.argv[6] else [])]
r=retro.Retro(retro.CORES['.sfc'],rom,os.path.dirname(out)); r.skip_film=False; r.flat=False; r.run(4380)
while r.count<4470:
    if r.count<4432:
        for s in range(1,int(os.environ.get('MEMBERS','4'))): r.poke(0x1000+s*0xA0,[0x81])
    r.run(1)
r.poke(0x50,[0])
for a,v in pk: r.poke(a,[v])
r.run(40); S=[]; M=dict(a='a',b='b',x='x',y='y',u='up',d='down',l='left',r='right',s='start')
n=0
while len(S)<cnt:
    k=keys[min(n,len(keys)-1)]; 
    if k in M: r.press(M[k],5); r.run(step-5)
    else: r.run(step)
    n+=1
    if n>first and n%every==0: r.frame_png(out+'.t.png'); w=r.wram(); S.append((f"{n}:{k} hp {[struct.unpack_from('<H',w,0x1048+s*0xA0)[0] for s in range(4)]}",Image.open(out+'.t.png').convert('RGB').copy()))
os.remove(out+'.t.png'); C=int(os.environ.get('COLS','6')); im=Image.new('RGB',(C*260,(cnt+C-1)//C*240),(30,30,34)); d=ImageDraw.Draw(im)
for i,(t,p) in enumerate(S): im.paste(p,(i%C*260,i//C*240+14)); d.text((i%C*260+2,i//C*240+1),t,fill='white')
im.save(out)
