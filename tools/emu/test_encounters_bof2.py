"""BoF2 walking encounters, original against patched, with the same walk and the same seeds.
The first room of a new game (area $76) is made a battle area: its entry of the rate table in a copy of
each ROM, and the area mode $0C9D = 3 while walking. Everything else is the game's own code.
usage: test_encounters_bof2.py <state> <out dir> <trials> <name=rom> ..."""
import sys,os,random,struct,time,ctypes as C
os.environ.setdefault("FF4_SAVE_FILL","0xFF")
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
state,out,N=sys.argv[1],sys.argv[2],int(sys.argv[3]); E=0x55A60+(0x76-0x20)*2
CTR=0x12DC          # checks since the last battle (the walker's $1C)
def peek(r,a):
    p=r.lib.retro_get_memory_data(retro.MEM_SYSTEM_RAM); return C.cast(p+a,C.POINTER(C.c_ubyte))[0]
def theory(rom,patched,row=2):
    """mean check of the battle: the game's bit table at $C05572 (64 bits per chance) and its chance rows"""
    prob=[sum(bin(x).count('1') for x in rom[0x5572+v*8:0x5572+v*8+8])/64 for v in range(64)]
    t=rom[0x19DE6:0x19DE6+32]+bytes([0x50]); safe,forced=(13,72) if patched else (5,64); alive=1.; mean=0.
    for c in range(1,forced+1):
        v=0 if c<safe else t[row*8+min(c>>3,8)]; v>>=patched; q=1. if c>=forced or v>=64 else prob[v]; mean+=alive*q*c; alive*=1-q
    return mean
res={}
for a in sys.argv[4:]:
    name,p=a.split('=',1); rom=bytearray(open(p,'rb').read()); rom[E:E+2]=bytes([3,0xFE]); q=f"{out}/enc_{name}.sfc"; open(q,'wb').write(rom)
    r=retro.Retro(retro.CORES['.sfc'],q,out); r.skip_film=False; r.flat=False; r.run(5); rnd=random.Random(7); got=[]; t0=time.time()
    for n in range(N):
        r.load_state(state); r.run(1); r.poke(0xD6,struct.pack('<H',rnd.randrange(1,65536))); r.poke(0x0C86,[0]); last=0; hit=None
        for f in range(2600):
            r.held={retro.BUTTONS['up' if f//48%2 else 'down']}; r.poke(0x0C9D,[3]); r.poke(0xFFF8,[peek(r,0xFFF8)&0xFD]); r.run(1)
            last=peek(r,CTR) or last
            if peek(r,0x0C86)==4: hit=f; break
        r.held=set(); got.append((last+1,hit))
    v=sorted(x for x,h in got if h is not None); res[name]=v
    print(f"{name}: {len(v)} battles of {len(got)} walks; battle on check: earliest {v[0]}, median {v[len(v)//2]}, mean {sum(v)/len(v):.1f}, latest {v[-1]}; the tables predict a mean of {theory(rom,name=='patched'):.1f}  ({time.time()-t0:.0f} s)\n   {v}")
if 'original' in res and 'patched' in res:
    a,b=res['original'],res['patched']; ok=min(a)>=5 and min(a)<13 and max(a)<=64 and min(b)>=13 and max(b)<=72 and sum(b)/len(b)>sum(a)/len(a)
    print("ENCOUNTERS","PASS" if ok else "FAIL")
