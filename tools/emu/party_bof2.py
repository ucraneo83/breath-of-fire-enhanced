"""Test help: the demo battle with a party of four (their starting stats from the ROM, put in work RAM before it loads).
As a module: boot(rom,out) -> Retro in the battle. usage: party_bof2.py <rom> <out.png> [frames,...]"""
import sys,os,struct
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
STAT,PARTY=0x87C,0x51E0
def names(rom): return {rom[STAT+i*64:STAT+i*64+4]:i for i in range(19)}
def boot(rom,out,ids=None,until=4500,lv=None):
    b=open(rom,'rb').read(); r=retro.Retro(retro.CORES['.sfc'],rom,out); r.skip_film=False; r.flat=False; r.run(4300)
    if ids:
        for f in range(4300,until):
            if r.wram()[0x1000]==0 or f<4400:
                for s,i in enumerate(ids): r.poke(PARTY+s*64,b[STAT+i*64:STAT+i*64+64])
            r.run(1)
    else: r.run(until-4300)
    return r
if __name__=="__main__":
    rom,out=sys.argv[1:3]; b=open(rom,'rb').read(); print("stat table:",[(i,b[STAT+i*64:STAT+i*64+4],'nr',b[STAT+i*64+6],'lv',b[STAT+i*64+7]) for i in range(19)])
    r=boot(rom,os.path.dirname(out),until=4400); w=r.wram(); print("before the battle, party memory:"); [print("  ",hex(PARTY+s*64),w[PARTY+s*64:PARTY+s*64+24].hex(' ')) for s in range(6)]
    print("around:",w[0x51A0:0x51E0].hex(' ')); r.run(100); w=r.wram(); [print("  rec",hex(0x1000+s*0x80),w[0x1000+s*0x80],w[0x1040+s*0x80:0x1050+s*0x80].hex(' ')) for s in range(4)]; print("  22/24 area dp:",w[0:0x40].hex(' '))
