"""BoF2 dash: walks in the first room (build/t/newgame.state), with and without B.
usage: test_dash_bof2.py <orig> <patched> <out>"""
import sys,os,struct
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image,ImageChops
orig,pat,out=sys.argv[1:4]; u16=lambda b,o:struct.unpack_from('<H',b,o)[0]
def boot(p,nm):
    b=bytearray(open(p,'rb').read()); b+=bytes(max(0,0x300000-len(b))); q=f"{out}/e_{nm}.sfc"; open(q,'wb').write(b); r=retro.Retro(retro.CORES['.sfc'],q,out); r.skip_film=False; r.flat=False; r.run(2); return r
def pic(r): r.frame_png(f"{out}/x.png"); return Image.open(f"{out}/x.png").convert('RGB').copy()
KEYS=("right","down","left","up","left","down","right","up")
bad=[]
def tour(r,b,dur):
    """each direction until the hero stands still for 40 frames; where he stopped, the frames he moved, the fastest frame"""
    r.load_state(f"{out}/newgame.state"); r.run(30); log=[]; pics=[]
    for k in KEYS:
        moved=top=tries=still=0; w=r.wram(); p=(u16(w,0x12C6),u16(w,0x12C9)); hold={retro.BUTTONS[k]}|({retro.BUTTONS['b']} if b else set())
        for f in range(dur*3):
            r.held=hold; r.run(1); w=r.wram(); q=(u16(w,0x12C6),u16(w,0x12C9)); s=abs(q[0]-p[0])+abs(q[1]-p[1]); p=q
            if s: moved+=1; still=tries=0; top=max(top,s)
            else: still+=1
            if still>30:                # a wall, or somebody talks: close the box and try again
                if tries==2: break
                tries+=1; still=0; r.held=set(); r.run(20); r.press('a',5); r.run(70)
        code=r.wram()[0x12DE]&7; bad.append(code) if code else None
        r.held=set(); r.run(40); log.append((k,p,moved,top)); pics.append(pic(r))
    return log,pics,r.wram()[0xFFE5]
ro=boot(orig,'o'); a,pa,_=tour(ro,False,600); a2,pa2,_=tour(ro,True,600)
rp=boot(pat,'p'); b,pb,_=tour(rp,False,600); c,pc,fl=tour(rp,True,600)
for n,x in(("original",a),("original + B",a2),("patched",b),("patched + B",c)): print(f"{n:13}",[(k,f"{p[0]:x},{p[1]:x}",m,t) for k,p,m,t in x])
stop=lambda x:[p for _,p,_,_ in x]; walked=[i for i,x in enumerate(a) if x[2]>8]
print("places reached with a walk (must not be 0):",len(walked),"of",len(a),"; flag after standing still",fl)
print("speed code left on while standing:",bad,"PASS" if walked and not bad else "FAIL"); print("WALK UNCHANGED","PASS" if walked and a==b else "FAIL"); print("SAME PLACES","PASS" if walked and stop(a)==stop(c) else "FAIL")
print("TWICE AS FAST","PASS" if walked and all(abs(c[i][2]*2-a[i][2])<=3 and c[i][3]==2*a[i][3] for i in walked) else "FAIL")
W=4; sh=Image.new('RGB',(W*260,2*len(KEYS)//W*228))
for i,q in enumerate(pa+pc): sh.paste(q,(i%W*260,i//W*228))
sh.save(f"{out}/dash2.png")
