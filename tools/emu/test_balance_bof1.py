"""BoF1 balance: original against patched, on snes9x. Battles are started with a test copy of each ROM whose
encounter check (8A:DE1C) always answers "battle number N"; all the rest is the game's own code.
  field   <rom> <out>              plays a new game up to where the hero walks, saves <out>/field1.state + picture
  bosses  <orig> <patched> <out>   HP and defence of the enemies in ten battles (0 = random)
  cerl    <orig> <patched> <out>   battles 61 and 1 with 10 HP left: does a hit kill? what does a victory pay?
  bugs    <orig> <patched> <out>   a P.Bug, 60 turns: how often does it choose poison instead of a bite?
  steps   <orig> <patched> <out>   world map rule: on which check does the battle come, 14 walks each"""
import sys,os,struct,random,ctypes as C
os.environ.setdefault("FF4_SAVE_FILL","0xFF")
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image
u16=lambda b,o:struct.unpack_from('<H',b,o)[0]
def boot(p,out):
    r=retro.Retro(retro.CORES['.sfc'],p,out); r.skip_film=False; r.flat=False; return r
def rom2(p): b=bytearray(open(p,'rb').read()); return b+bytes(0x200000-len(b))
F=lambda b,a:((b&0x7F)<<15)|(a&0x7FFF)
def force(p,q,n,scene=0x05):
    b=rom2(p); k=bytes([0xA9,scene,0xEB,0xA9,n,0x9C,0x90,0x10,0x38,0x6B]); o=F(0x8A,0xDE1C); b[o:o+len(k)]=k; b[F(0x87,0x8443)]=0x40; open(q,'wb').write(b)      # 94:EC40 = the entry of story battles
NAMES=[{open(p,'rb').read()[0x5A000+m*31:0x5A000+m*31+8] for p in sys.argv[2:4] if os.path.isfile(p)} for m in range(128)]      # the new text renames monsters
def strong(q):           # test copy: every hit on an enemy does 8192 (83:C4F0, once per hit)
    b=bytearray(open(q,'rb').read()); b[F(0x83,0xC4F0):F(0x83,0xC4F0)+4]=bytes([0x5C,0x00,0xF0,0xB7])
    k=bytes.fromhex('b94d00c9ffd009a000008414 5cfcc483 c08015 9009 a503d005 a200208614 5cfdc483'.replace(' ','')); b[0x1BF000:0x1BF000+len(k)]=k; open(q,'wb').write(b)
def enemies(w):          # field people use the same records: only with a monster's name
    return [(a,w[a+0x0E],u16(w,a+0x4C),u16(w,a+0x4E),u16(w,a+0x5F)) for a in range(0x1580,0x1580+0xA0*8,0xA0) if w[a] and w[a+0x0E]<128 and w[a+0x40:a+0x48] in NAMES[w[a+0x0E]]]
def walk(r,limit,stop):
    for f in range(limit):
        r.held={retro.BUTTONS['down' if f//40%2 else 'up']} if f//160%2 else {retro.BUTTONS['left' if f//40%2 else 'right']}
        r.run(1)
        if f%4==0 and stop(r): r.held=set(); return f
    r.held=set(); return None
def shot(r,out): r.frame_png(f"{out}/x.png"); return Image.open(f"{out}/x.png").convert('RGB').copy()
def sheet(S,p,c=4): im=Image.new('RGB',(c*260,(len(S)+c-1)//c*228)); [im.paste(q,(i%c*260,i//c*228)) for i,q in enumerate(S)]; im.save(p)
mode=sys.argv[1]
if mode=='field':
    out=sys.argv[3]; q=f"{out}/o2.sfc"; open(q,'wb').write(rom2(sys.argv[2])); r=boot(q,out); r.run(2000); S=[]
    def p(b,n=30): r.press(b,6); r.run(n)
    p("start",110); p("a",40); p("a",40)
    for _ in range(14): p("a")
    p("a",40); p("b",60); p("b",60); p("a",60); p("start",60); p("a",60); p("a",200)
    for k in range(90):
        p("a")
        if k%9==8: S.append(shot(r,out))
    r.run(60); r.save_state(f"{out}/field1.state"); w=r.wram(); open(f"{out}/area1.bin","wb").write(w[0xC8E:0xC90]); print("area",hex(u16(w,0xC8E)),"map kind",w[0xC90],"party",[(hex(a),w[a],w[a+0x40:a+0x44],u16(w,a+0x4E)) for a in range(0x1000,0x1500,0xA0) if w[a]]); sheet(S+[shot(r,out)],f"{out}/field1.png")
if mode in('bosses','cerl'):
    orig,pat,out=sys.argv[2:5]; T=open(orig,'rb').read()[0x5A000:]; S=[]; bad=0; L=(0,1,2,3,5,12,16,51,61,66) if mode=='bosses' else (61,1)
    for n in L:
        res={}
        for nm,p in(('orig',orig),('pat',pat)):
            q=f"{out}/f_{nm}.sfc"; force(p,q,n); mode=='cerl' and n==61 and strong(q); r=boot(q,out); r.run(2); r.load_state(f"{out}/field1.state"); f=walk(r,900,lambda r:enemies(r.wram()))
            if f is None: print(n,nm,"no battle"); continue
            r.run(60); w=r.wram(); res[nm]=enemies(w)
            if n in(0,1,16): r.run(200); S.append(shot(r,out))
            if mode=='cerl':        # the enemies start with 10 HP: every hit of the hero is deadly
                gold=lambda w:int.from_bytes(w[0x5020:0x5023],'little'); xp=lambda w:int.from_bytes(w[0x1054:0x1057],'little')
                w=r.wram(); g0,x0=gold(w),xp(w); n!=61 and r.poke(0x1580+0x4E,struct.pack('<H',10)); low=65535; out_=None; trace=[]; prev=0
                for t in range(2400):
                    if t%8==0: r.poke(0x104E,struct.pack('<H',20))
                    r.held={retro.BUTTONS['a']} if t%24<5 else set(); r.run(1)
                    w=r.wram(); live=bool(enemies(w))
                    if live and out_ is None:
                        h=u16(w,0x1580+0x4E)
                        if h!=prev: trace.append((t,h)); prev=h
                        low=min(low,h)
                    elif out_ is None: out_=t
                    if t%800==799: S.append(shot(r,out))
                w=r.wram(); res[nm]=(low,out_ is not None,xp(w)-x0,gold(w)-g0); print(f"battle {n} {nm}: lowest HP {low}, enemy gone at frame {out_}, EXP +{res[nm][2]}, gold +{res[nm][3]}, HP (frame, value) {trace[:3]} .. {trace[-4:]}")
        if mode=='cerl' and len(res)==2:
            o,q_=res['orig'],res['pat']; ok=(o[0]==0 and q_[0]==1) if n==61 else (o[2:]==q_[2:] and o[2]>0); bad+=not ok; print("CERL" if n==61 else "WIN","PASS" if ok else "FAIL")
        if mode=='bosses' and len(res)==2:
            for a,b in zip(res['orig'],res['pat']):
                m=a[1]; hp=u16(T,m*31+9); d=2*T[m*31+16]; cut=lambda v:v-(v>>2) if n else v
                k=T[m*31+27]; part=lambda v:v if k==255 or not k&15 else v-(v>>4)*(k&15)
                want=(part(hp if hp>=0xFF00 else cut(hp)),cut(d)); ok=(b[2],b[4])==want and (a[2],a[4])==(part(hp),d) and a[1]==b[1]; bad+=not ok
                print(f"battle {n}: enemy {m} HP {a[2]} -> {b[2]} (GBA {want[0]}), defence {a[4]} -> {b[4]} (GBA {want[1]})","ok" if ok else "WRONG")
        elif mode=='bosses': bad+=1
    sheet(S,f"{out}/{mode}1.png"); 
    if mode=='bosses': print("BOSSES","PASS" if not bad else "FAIL")
if mode=='bugs':         # test copies: every group of monsters is the one with a P.Bug; 83:BADE (special) and 83:B94E (attack) count
    orig,pat,out=sys.argv[2:5]; res={}
    for nm,p in(('orig',orig),('pat',pat)):
        q=f"{out}/b_{nm}.sfc"; force(p,q,0); b=bytearray(open(q,'rb').read()); P=F(0x8B,0xB900)
        for f in range(1,0xD0): b[P+2*f:P+2*f+2]=struct.pack('<H',0x1DC)
        assert bytes(b[P+0x1DC:P+0x1DF])==bytes([0x46,2,1]) and bytes(b[F(0x83,0xBADE):][:5])==bytes.fromhex('A508993700') and bytes(b[F(0x83,0xB94E):][:5])==bytes.fromhex('A902997800')
        b[F(0x83,0xBADE):F(0x83,0xBADE)+5]=bytes.fromhex('2200F1B7EA'); b[F(0x83,0xB94E):F(0x83,0xB94E)+5]=bytes.fromhex('2210F1B7EA'); o=F(0xB7,0xF100); assert not any(b[o:o+32])
        k=bytes.fromhex('AFE8FF7E1A8FE8FF7EA5089937006B'); b[o:o+len(k)]=k; k=bytes.fromhex('AFE9FF7E1A8FE9FF7EA9029978006B'); b[o+16:o+16+len(k)]=k
        open(q,'wb').write(b); r=boot(q,out); r.run(2); r.load_state(f"{out}/field1.state"); f=walk(r,900,lambda r:enemies(r.wram())); r.poke(0xFFE8,[0,0]); n=0; seen=0; used=[0]*4
        for t in range(27000):
            w=r.wram() if t%8==0 else w; live=[a for a in range(0x1580,0x1580+0xA0*8,0xA0) if w[a+0x40:a+0x48] in NAMES[70]]; n=max(n,len(live))
            if t%8==0:
                r.poke(0x104E,struct.pack('<H',20))                                   # the hero and the bugs stay alive
                for a in live: r.poke(a+0x4E,struct.pack('<H',200))
                now=w[0xFFE8]+w[0xFFE9]; used[(w[0xF29]>>4)&3]+=now-seen; seen=now     # which of the four table values the turn used
                if now>=60: break
            r.held={retro.BUTTONS['a']} if t%24<5 else set(); r.run(1)
        if nm=='pat' or 1: shot(r,out).save(f"{out}/bugs_{nm}.png")
        res[nm]=(w[0xFFE8],w[0xFFE9],n); print(nm,"P.Bugs",n,"poison",w[0xFFE8],"bite",w[0xFFE9],"frames",t,"turns per table value",used)
    (a,b_,m),(c,d,n)=res['orig'],res['pat']; print("BUGS","PASS" if m==n==1 and a>=40 and b_==0 and c+d>=40 and 0<c/(c+d)<.35 else "FAIL")
if mode=='steps':
    orig,pat,out=sys.argv[2:5]; res={}
    for nm,p in(('orig',orig),('pat',pat)):
        b=rom2(p); area=u16(open(f"{out}/area1.bin",'rb').read(),0); b[F(0xA9,0xE8EC)+area]=1; o=F(0x8A,0xDE59); b[o:o+2]=bytes([0x80,0x13]); q=f"{out}/s_{nm}.sfc"; open(q,'wb').write(b)
        r=boot(q,out); r.run(2); rnd=random.Random(5); got=[]
        for t in range(14):
            r.load_state(f"{out}/field1.state"); r.run(1); r.poke(0xD0,bytes([rnd.randrange(4)]+[rnd.randrange(256) for _ in range(4)])); r.poke(0x1090,[0]); last=[0]
            def stop(r):
                w=r.wram(); last[0]=max(last[0],w[0x1090]); return bool(enemies(w))
            f=walk(r,3000,stop); got.append(last[0]+1 if f is not None else None)
        res[nm]=got; v=[x for x in got if x]; print(nm,"battle on check",sorted(v),"mean %.1f"%(sum(v)/max(1,len(v))),"no battle in",got.count(None))
    a=[x for x in res['orig'] if x]; b=[x for x in res['pat'] if x]; print("STEPS","PASS" if a and b and min(a)>=9 and min(a)<13 and min(b)>=13 and len(b)>=10 else "FAIL")
