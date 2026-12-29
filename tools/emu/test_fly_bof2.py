"""BoF2: dash in the air. The walker is put into the flying mode ($12C1 = $2E) in the first room; that mode asks no wall.
usage: test_fly_bof2.py <before> <after> <out>   (out holds newgame.state, taken after the opening talk)"""
import sys,os,struct
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image,ImageChops
old,new,out=sys.argv[1:4]; u16=lambda b,o:struct.unpack_from('<H',b,o)[0]
def boot(p,nm):
    b=bytearray(open(p,'rb').read()); q=f"{out}/e_{nm}.sfc"; open(q,'wb').write(b); r=retro.Retro(retro.CORES['.sfc'],q,out); r.skip_film=False; r.flat=False; r.run(2); return r
put=lambda r,a,v: r.poke(a,bytes([v]))
def fly(r,keys,b=False,auto=False):
    """a step at a time: the frames each took, the fastest frame, where it ended, the picture after it"""
    r.load_state(f"{out}/newgame.state"); r.run(30); r.held=set(); put(r,0x500B,(r.wram()[0x500B]&0x7F)|(0x80 if auto else 0)); put(r,0x12C2,0); put(r,0x12C1,0x2E); r.run(4); log=[]; pics=[]
    for k in keys:
        w=r.wram(); p=(u16(w,0x12C6),u16(w,0x12C9)); s0=p; moved=top=0
        for f in range(40):
            hold={retro.BUTTONS[k]} if f<3 else set()
            r.held=hold|({retro.BUTTONS['b']} if b else set()); r.run(1); w=r.wram(); q=(u16(w,0x12C6),u16(w,0x12C9)); d=abs(q[0]-p[0])+abs(q[1]-p[1]); p=q
            if d: moved+=1; top=max(top,d)
        r.held=set(); r.run(10); w=r.wram(); r.frame_png(f"{out}/x.png"); pics.append(Image.open(f"{out}/x.png").convert('RGB').copy()); log.append((k,(p[0]-s0[0],p[1]-s0[1]),moved,top,w[0x12C1]))
    return log,pics
keys=("left","left","down","right","up","down","left","up"); R={}
ro=boot(old,'o'); R["old"]=fly(ro,keys); R["old + B"]=fly(ro,keys,True)
rn=boot(new,'n'); R["new"]=fly(rn,keys); R["new + B"]=fly(rn,keys,True); R["new, Auto"]=fly(rn,keys,False,True); R["new, Auto + B"]=fly(rn,keys,True,True)
for n,(l,_) in R.items(): print(f"{n:14}",[(k,d,m,t) for k,d,m,t,_ in l])
ok=lambda n,c: print(n,"PASS" if c else "FAIL")
base=R["old"][0]; ends=[x[1] for x in base]
ok("FLYING AT ALL (every step moves a square, mode stays)",all(abs(d[0])+abs(d[1])==16 and m==16 and c==0x2E for _,d,m,_,c in base))
ok("SLOW AS BEFORE",R["new"][0]==base and R["new, Auto + B"][0]==base)
for n in ("new + B","new, Auto"):
    l,p=R[n]; ok(f"{n}: TWICE AS FAST, SAME PLACES",[x[1] for x in l]==ends and all(m==8 and t==2 for _,_,m,t,_ in l))
    diff=[sum(1 for v in ImageChops.difference(a,b).convert('L').getdata() if v) for a,b in zip(R["new"][1],p)]; print("  points that differ in the picture after each step:",diff)
w=Image.new('RGB',(4*256,2*224))
for i in range(4): w.paste(R["new"][1][i*2].resize((256,224)),(i*256,0)); w.paste(R["new + B"][1][i*2].resize((256,224)),(i*256,224))
w.save(f"{out}/fly.png")
