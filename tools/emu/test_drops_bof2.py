"""BoF2: where the GBA's items are found. usage: test_drops_bof2.py list|battle|shop <patched rom> <out dir>
  list   : a test copy calls our routine RareFind with all 65,536 states of the game's random number for each monster of the list
           and for three others: how often does it give what?
  battle : the demo battle with its monsters put in the list at 255 of 256: the thing is won and lies in the bag as the right kind
  shop   : a test copy takes everybody for the fish seller of TownShip: the list, and a Marlin bought by buttons"""
import sys,os,struct,collections
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image
mode,rom,out=sys.argv[1:4]; B=bytearray(open(rom,'rb').read()); assert B[0xE237]==0x22; H=B[0xE238]|B[0xE239]<<8; bad=0; S=[]
T=B.index(bytes([0xE2,0x10,0xA6,0x50,0x6B]),H)+5; LIST=[]          # the list stands behind the routine
o=T
while B[o]!=0xFF: LIST.append(tuple(B[o:o+3])); o+=3
name=lambda m:bytes(B[0x59000+32*m:][:8]).rstrip(b"\0").decode(); item=lambda i:bytes(B[0x70000+16*i:][:8]).rstrip(b"\0").decode()
def check(n,ok,info): global bad; bad+=not ok; print(" ","ok  " if ok else "FAIL",n,info)
def boot(b,nm): p=f"{out}/{nm}.sfc"; open(p,'wb').write(b); r=retro.Retro(retro.CORES['.sfc'],p,out); r.skip_film=False; r.flat=False; return r
if mode=="list":
    # test copy: tools/emu/test_drops_bof2.asm, a loop round RareFind
    import subprocess,ctypes as C
    p=f"{out}/drops.sfc"; assert not any(B[0x25FD00:0x25FE00]); open(p,"wb").write(B); q=subprocess.run([os.environ.get("ASAR","asar"),__file__[:-2]+"asm",p],capture_output=True,text=True); assert q.returncode==0,q.stdout+q.stderr
    r=boot(open(p,"rb").read(),"drops"); r.run(4400); r.save_state(f"{out}/drops.state")
    M=C.cast(r.lib.retro_get_memory_data(retro.MEM_SAVE_RAM),C.POINTER(C.c_ubyte))
    for m in sorted({m for m,_,_ in LIST})+[0,69,112]:
        r.load_state(f"{out}/drops.state"); r.run(1); M[0x7F00]=m; M[0x7F01]=M[0x7F02]=0
        for t in range(120):
            r.run(10)
            if M[0x7F02]: break
        w=r.sram(); n={i:struct.unpack_from("<H",w,0x7000+2*i)[0] for i in range(1,256)}; n={i:c for i,c in n.items() if c}; want=[(c,i) for a,c,i in LIST if a==m]
        ok=bool(M[0x7F02]) and set(n)=={i for _,i in want} and all(abs(n[i]/65536*256/c-1)<.12 for c,i in want)
        check(name(m),ok,", ".join(f"{item(i)} {c} of 65536 = 1 in {65536/c:.0f}" for i,c in n.items()) or "nothing")
if mode=="battle":
    for want in ([int(x,16) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else (0x5A,0xB0,0xB2)):
        b=bytearray(B); r=None; b[T:T+3*len(LIST)]=b"".join(bytes([m,255,want]) for m in range(0))+bytes([0xFE,0,0])*len(LIST)
        assert name(179)=="Harpy"; b[T:T+3]=bytes([179,255,want])                      # the demo's monster ($0E when it is loaded)
        for i in range(19): b[0x87C+i*64+0x16:0x87C+i*64+0x18]=bytes([0xB0,0x11])      # the hero wins quickly
        r=boot(b,"dropb"); r.run(4380); r.poke(0x50,[0]); 
        while r.count<4470: r.run(1)
        r.poke(0x50,[0]); r.run(40); r.poke(0x5060,bytes(32)); got=None
        for n in range(90):
            r.press('a',5); r.run(19); w=r.wram(); L=[(w[a],w[a+1]) for a in range(0x5060,0x5080,2) if w[a]]
            if L or n>60: got=L; r.run(30); r.frame_png(f"{out}/x.png"); S.append(Image.open(f"{out}/x.png").convert('RGB').copy()); break
        kind=0x01 if want<0x5C else 0x11 if want<0xB2 else 0x21; check(item(want),bool(got) and got[0]==(want,kind),f"in the bag (item, kind and number): {[(hex(a),hex(c)) for a,c in got or []]}")
if mode=="shop":
    # C3:F64A looks for the record of the person in front of the hero: here always the fish seller's in TownShip (C7:894A, +7 = 2 a shop, +8 = 43)
    b=bytearray(B); assert b[0x3F64A:0x3F64D]==bytes([0xAE,0xDA,0x12]) and b[0x78951]==2 and b[0x78952]==43; b[0x3F64A:0x3F64F]=bytes([0xA2,0x4A,0x89,0x18,0x60])
    last=None; r=boot(b,"shop"); r.run(2); M=dict(a='a',b='b',u='up',d='down',l='left',r='right')
    for k in (sys.argv[4] if len(sys.argv)>4 else "...a.a.a.a.a.dddddda."):
        if S==[]: r.load_state(f"{out}/walk2.state"); r.run(2); r.poke(0x504A,[0x10,0x27,0]); r.poke(0x5060,bytes(16)); r.poke(0xE71,[0]); r.poke(0x1CA8,[0,2]); r.poke(0xC86,[2]); r.run(3)     # as after A was pressed in front of a person
        if k=='.': r.run(60)
        else: r.press(M[k],5); r.run(35)
        w=r.wram(); r.frame_png(f"{out}/x.png"); S.append(Image.open(f"{out}/x.png").convert('RGB').copy()); now=(int.from_bytes(w[0x504A:0x504D],'little'),w[0x5060:0x5068].hex(" ")); now!=last and print(" ",len(S)-1,k,"money and bag",*now); last=now
    check("a Marlin bought",now==(8000,"4f 01 00 00 00 00 00 00"),now)
if S: im=Image.new('RGB',(5*260,(len(S)+4)//5*228)); [im.paste(q,(i%5*260,i//5*228)) for i,q in enumerate(S)]; im.save(f"{out}/drops_{mode}.png")
print("DROPS",mode.upper(),"PASS" if not bad else "FAIL")
