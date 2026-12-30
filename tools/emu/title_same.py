#!/usr/bin/env python3
"""title_same.py <ours.sfc> <base.sfc> <out.png> <frames> [START frame ...]: is our title the title of the ROM we build on? (Breath of Fire II: the finished
retranslation, not build/base_bof2.sfc, which fails its own checksum test.) Both run with the
same buttons from power-on without a save; every fifth picture is compared. Sheet: eight pictures of ours."""
import sys,os,hashlib
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image
ours,base,out,n=sys.argv[1:4]+[int(sys.argv[4])]; press=[int(x) for x in sys.argv[5:]]; t=out+".t.png"; keep={}
def run(rom,shots):
    r=retro.Retro(retro.CORES[".sfc"],rom,os.path.dirname(out)); r.skip_film=False; r.flat=False; L=[]
    for f in range(5,n+1,5):
        if f-5 in press: r.press("start",5)
        while r.count<f: r.run(f-r.count)
        r.frame_png(t); im=Image.open(t).convert("RGB"); L.append(hashlib.md5(im.tobytes()).hexdigest())
        if shots and f%(n//8)<5 and len(keep)<8: keep[f]=im.copy()
    return L
A=run(ours,True); B=run(base,False); os.remove(t); d=[5*(i+1) for i,(a,b) in enumerate(zip(A,B)) if a!=b]
print(os.path.basename(ours),"START at",press,":",len(A),"pictures,",len(set(A)),"kinds, not the same in",len(d),d[:12],"..",d[-1:])
s=Image.new("RGB",(4*260,2*228),(80,80,80)); [s.paste(q.resize((256,224)),(i%4*260,i//4*228)) for i,q in enumerate(keep.values())]; s.save(out)
