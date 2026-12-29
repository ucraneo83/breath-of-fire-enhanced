"""BoF1: where the GBA's four items are found. usage: test_drops_bof1.py list|battle|usual|wear <patched rom> <out dir>
  list   : a test copy calls our routine RareFind with all 1,024 states of the random number, for each monster of the list and three others
  battle : each monster of the list, met and beaten in the field, with the chance at 255 of 256: the message, and the item in the bag as the right kind
  usual  : a monster that is not in the list, with its usual chance at 255 of 256: one of the two things of its pair, on both ROMs (4th argument: the original)
  wear   : see below
Needs <out>/field1.state (test_balance_bof1.py field)."""
import sys,os,struct,subprocess,ctypes as C
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image
mode,rom,out=sys.argv[1:4]; F=lambda b,a:((b&0x7F)<<15)|(a&0x7FFF)
def rom2(p): b=bytearray(open(p,'rb').read()); return b+bytes(0x200000-len(b))
B=rom2(rom); H=F(B[F(0x84,0xC1BD)],B[F(0x84,0xC1BB)]|B[F(0x84,0xC1BC)]<<8); assert B[F(0x84,0xC1BA)]==0x22
T=B.index(b"\x5C\xC0\xC9\x80",H)+4; LIST=[]; o=T                    # the list stands behind the routine's last jump
while B[o]!=0xFF: LIST.append(tuple(B[o:o+3])); o+=3
WORD={0xF0:0x110F,0xF1:0x2110,0xF2:0x213A,0xF3:0x217D}              # as the GBA gives them (0x0809D4D4)
dec=lambda b:"".join(chr(c-32) if 0x81<=c<=0x9A else chr(c-128) if 0xC1<=c<=0xDA else "." if c==0x2E else "?" for c in b if c)
mon=lambda m:dec(B[0x5A000+31*m:][:8])
def item(w): k=w>>12; return dec(B[F(0xA7,(0xF200,0xE200,0xE800)[k])+(14,16,16)[k]*(w&255):][:8])
bad=0; S=[]; ROMS=[B]+[open(p,'rb').read() for p in sys.argv[4:5] if os.path.isfile(p)]      # the new text renames monsters
def check(n,ok,info=""): global bad; bad+=not ok; print(" ","ok  " if ok else "FAIL",n,info)
def boot(b,nm): p=f"{out}/{nm}.sfc"; open(p,'wb').write(b); r=retro.Retro(retro.CORES['.sfc'],p,out); r.skip_film=False; r.flat=False; return r
def field(b,m):          # test copy: every step brings a battle, every group is one monster m, every hit does 8192
    k=bytes([0xA9,0x05,0xEB,0xA9,0,0x9C,0x90,0x10,0x38,0x6B]); o=F(0x8A,0xDE1C); b[o:o+len(k)]=k; b[F(0x87,0x8443)]=0x40
    P=F(0x8B,0xB900); assert bytes(b[P+0x1DC:P+0x1DF])==bytes([0x46,2,1]); b[P+0x1DC]=m
    for f in range(0xD0): b[P+2*f:P+2*f+2]=struct.pack('<H',0x1DC)
    for i in range(89): b[0x59C00+5*i:0x59C00+5*i+4]=bytes([1,0,1,0])      # hardly any EXP and gold: no level-up messages before the thing
    b[F(0x83,0xC4F0):F(0x83,0xC4F0)+4]=bytes([0x5C,0x00,0xF0,0xB7]); k=bytes.fromhex('b94d00c9ffd009a000008414 5cfcc483 c08015 9009 a503d005 a200208614 5cfdc483'.replace(' ','')); assert not any(b[0x1BF000:0x1BF000+len(k)]); b[0x1BF000:0x1BF000+len(k)]=k; return b
def fight(r,m,limit=4500):          # walks into the battle and presses A; returns the bag when something is in it or the battle is over
    r.run(2); r.load_state(f"{out}/field1.state"); r.run(1); nm={bytes(R[0x5A000+31*m:][:8]) for R in ROMS}; alive=lambda w:any(w[a] and w[a+0x40:a+0x48] in nm for a in range(0x1580,0x1580+0xA0*8,0xA0))
    for f in range(900):
        r.held={retro.BUTTONS['down' if f//40%2 else 'up']} if f//160%2 else {retro.BUTTONS['left' if f//40%2 else 'right']}; r.run(1)
        if f%4==0 and alive(r.wram()): break
    else: r.held=set(); return None
    r.held=set(); r.poke(0x5140,bytes(0x60)); gone=None; got=None
    for t in range(limit):
        if t%8==0: r.poke(0x104E,struct.pack('<H',20))
        r.held={retro.BUTTONS['a']} if t%24<5 and (got is None or t<got[0]+150) else set(); r.run(1)
        if t%4==0:
            w=r.wram()
            if gone is None and not alive(w): gone=t
            L=[(w[a+1]<<8|w[a]) for a in range(0x5140,0x51A0,2) if w[a+1]]
            if L and got is None: got=(t,L)
            if got and t>got[0]+260 or gone and t>gone+900: break
    r.held=set(); r.frame_png(f"{out}/x.png"); S.append(Image.open(f"{out}/x.png").convert('RGB').copy()); return got[1] if got else []
if mode=="list":
    p=f"{out}/drops1.sfc"; b=bytearray(B); assert not any(b[0x1BF800:0x1BF900]); field(b,LIST[0][0]); open(p,"wb").write(b)
    q=subprocess.run([os.environ.get("ASAR","asar"),__file__[:-2]+"asm",p],capture_output=True,text=True); assert q.returncode==0,q.stdout+q.stderr
    r=boot(open(p,"rb").read(),"drops1"); M=C.cast(r.lib.retro_get_memory_data(retro.MEM_SAVE_RAM),C.POINTER(C.c_ubyte)); r.run(2); M[0x1F02]=1
    old=r.load_state
    for m in [m for m,_,_ in LIST]+[70,0,125]:
        def load(p,m=m): old(p); M[0x1F00]=m; M[0x1F02]=0
        r.load_state=load; fight(r,LIST[0][0]); w=r.sram(); n={i:struct.unpack_from("<H",w,0x1000+2*i)[0] for i in range(256)}; n={i:c for i,c in n.items() if c}; wrong=n.pop(256,0) or struct.unpack_from("<H",w,0x1200)[0]
        want={i:4*c for a,c,i in LIST if a==m}; check(mon(m),M[0x1F02]==1 and n==want and not wrong,(", ".join(f"{item(WORD[i])} {c} of 1024 = 1 in {1024/c:.0f}" for i,c in n.items()) or "nothing")+f"; wrong answers {wrong}")
if mode=="battle":
    for k,(m,c,i) in enumerate(LIST):
        b=field(bytearray(B),m); b[T+3*k+1]=255; got=fight(boot(b,"dropb1"),m); check(f"{mon(m)} beaten",got==[WORD[i]],f"in the bag: {[(hex(w),item(w)) for w in got or []]}")
if mode=="usual":
    for nm,p in (("patched",rom),("original",sys.argv[4])):
        for m in (70,21,87):
            b=field(rom2(p),m); b[F(0x81,0xF38F):F(0x81,0xF38F)+4]=bytes([255]*4); g=B[0x5A000+31*m+20]; pair=B[F(0x8B,0x9C04)+5*g]; two=tuple(B[F(0x8B,0xBEA0)+2*pair:][:2])
            got=fight(boot(b,"dropb1"),m); check(f"{nm}: {mon(m)} beaten",bool(got) and len(got)==1 and got[0]>>8==1 and got[0]&255 in two,f"{[item(w) for w in got or []]} of {[item(0x100|x) for x in two] if 0 else [dec(B[F(0xA7,0xF200)+14*x:][:8]) for x in two]}")
if mode=="wear":         # each of the eight heroes puts on all four by buttons, then strikes a Golem (3000 HP) with S.Arms; needs <out>/out1.state
    M=dict(e='select',a='a',b='b',u='up',d='down',l='left',r='right'); u=lambda w,o:w[o]|w[o+1]<<8; who=[int(x) for x in sys.argv[4]] if len(sys.argv)>4 else range(8)
    power=lambda x:B[F(0xA7,(0,0xE200,0xE800)[x>>12])+16*(x&255)+15]
    for i in who:
        b=field(bytearray(B),94); b[F(0x83,0xC4F0):F(0x83,0xC4F0)+4]=B[F(0x83,0xC4F0):F(0x83,0xC4F0)+4]       # usual damage
        r=boot(b,f"wear{i}"); r.run(2); r.load_state(f"{out}/out1.state"); r.run(2); r.poke(0x100E,[i]); r.poke(0x5140,struct.pack("<4H",0x110F,0x2110,0x213A,0x217D)+bytes(60)); w0=r.wram()
        def keys(k):
            for c in k: r.run(60) if c=='.' else (r.press(M[c],5),r.run(35))
        def pic(): r.frame_png(f"{out}/wear{i}.png"); S.append(Image.open(f"{out}/wear{i}.png").convert('RGB').copy())
        keys("e..ara.a.a"); keys("rarad"); keys("lla."); w=r.wram(); pic(); old=[u(w0,0x1068+2*k) for k in range(4)]; now=[u(w,0x1068+2*k) for k in range(4)]
        atk=u(w,0x105D)-u(w0,0x105D); df=u(w,0x105F)-u(w0,0x105F); check(f"hero {i} wears all four",now==[0x110F,0x213A,0x2110,0x217D] and atk==255-power(old[0]) and df==sum(map(power,now[1:]))-sum(map(power,old[1:])),f"attack +{atk}, defence +{df}, {[hex(x) for x in now]}")
        keys("bbbbbb.."); hp=3000; low=None; foe=lambda w:[a for a in range(0x1580,0x1580+0xA0*8,0xA0) if w[a] and w[a+0x40:a+0x48]==bytes(B[0x5A000+31*94:][:8])]
        for f in range(900):
            r.held={retro.BUTTONS['down' if f//40%2 else 'up']} if f//160%2 else {retro.BUTTONS['left' if f//40%2 else 'right']}; r.run(1)
            if f%4==0 and foe(r.wram()): break
        for t in range(1500):
            if t%8==0: r.poke(0x104E,struct.pack('<H',20))
            r.held={retro.BUTTONS['a']} if t%24<5 and low is None else set(); r.run(1)
            if t%4==0:
                w=r.wram(); L=foe(w); h=min([u(w,a+0x4E) for a in L],default=hp)
                if h<hp and low is None: low=h; at=t; pic()
                if low is not None and t>at+90: low=min([u(w,a+0x4E) for a in L],default=0); break      # the HP count down
        pic(); check(f"hero {i} strikes with it",low is not None and 2500<low<2970,f"Golem {hp} -> {low}")
if S: im=Image.new('RGB',(4*260,(len(S)+3)//4*228)); [im.paste(q,(i%4*260,i//4*228)) for i,q in enumerate(S)]; im.save(f"{out}/drops1_{mode}.png")
print("DROPS1",mode.upper(),"PASS" if not bad else "FAIL")
