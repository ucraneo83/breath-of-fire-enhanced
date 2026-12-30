"""songs.py 1|2 orig|ours <boot keys> <first> <last>: asks the game for every song (its own 'play a song' routine, called in place of a
cursor sound in a test copy), 4.5 seconds each; writes build/snd/<game>_<which>.npz: sound memory of the sound chip after 2 and 4.5 s, and the audio."""
import sys,os,ctypes as C
import numpy as np
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,"tools/emu"); import retro
g,which,keys,a,z=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4],16),int(sys.argv[5],16)
O={"1":"roms/bof1/snes/Breath of Fire (USA).sfc","2":"roms/bof2/snes/Breath of Fire II (USA).sfc"}[g]
b=bytearray(open(O if which=="orig" else f"build/bof{g}.sfc","rb").read()); b=b[512:] if len(b)%1024==512 else b
call=bytes.fromhex("22e6f194" if g=="1" else "2292a3c0"); code=bytes.fromhex("08c210da5ae220afF0ff7e8ff2ff7e")+call+bytes.fromhex("c2107afa286b")
if g=="1":                        # the first game: once, in its routine that goes on with a task (80:80DE)
    code=bytes.fromhex("08c23048da5a8be220a98048abafF1ff7ec9A5d012a9008fF1ff7eafF0ff7e8ff2ff7e")+call+bytes.fromhex("abc2307afa6828088bc2205ce28080")
    b[0x179F00:0x179F00+len(code)]=code; assert b[0xDE:0xE3]==bytes.fromhex("088bc2203b"); b[0xDE:0xE2]=bytes.fromhex("5c009faf")
else: b[0x1C5300:0x1C5300+len(code)]=code; b[0xA421:0xA425]=bytes.fromhex("5c0053dc")
p=f"build/snd/{g}_{which}.sfc"; open(p,"wb").write(b)
class R(retro.Retro):
    pcm=None
    def _audio(s,data,frames):
        if s.pcm is not None and data: s.pcm.append(C.string_at(data,frames*4))
        return frames
r=R(retro.CORES['.sfc'],p,"build/snd"); r.skip_film=False; r.flat=False
M=dict(s='start',a='a',b='b',u='up',d='down',l='left',r='right',e='select')
if keys.startswith("@"): r.run(2); r.load_state(keys[1:]); r.run(30); keys=""
for k in keys:
    if k=='.': r.run(60)
    else: r.press(M[k],5); r.run(35)
r.frame_png(f"build/snd/{g}_{which}.png"); st=f"build/snd/{g}_{which}.state"; r.save_state(st)
def apu():
    q=f"build/snd/{g}_{which}.t"; r.save_state(q); d=open(q,"rb").read(); i=d.find(b"SND:"); assert i>0; n=int(d[i+4:i+10]); return d[i+11:i+11+n][:65536]
key=os.environ.get("KEY","down"); out={}
for n in range(a,z+1):
    r.load_state(st); r.run(1+int(os.environ.get("LATE","0"))); r.poke(0xFFF0,[n,0xA5,0xEE]); r.pcm=None; r.press(key,5); r.pcm=[]
    r.run(120); hit=r.wram()[0xFFF2]==n; m1=apu(); r.run(150); m2=apu(); w=np.frombuffer(b"".join(r.pcm),np.int16)
    out[f"m1_{n}"]=np.frombuffer(m1,np.uint8); out[f"m2_{n}"]=np.frombuffer(m2,np.uint8); out[f"a_{n}"]=w
    print("%02x"%n,"asked" if hit else "NOT ASKED","loud %d"%(np.abs(w.astype(int)).mean()),flush=True)
np.savez_compressed(f"build/snd/{g}_{which}{os.environ.get("TAG","")}_{a:02x}.npz",**out)
