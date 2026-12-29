"""Every battle scene ($2BB-$2FF) with the battle window: above the window the picture must be the original's, dot for dot.
usage: backgrounds_bof2.py <original rom> <rom> <sheet.png>"""
import sys,os,struct
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image,ImageDraw
out=sys.argv[3]; R={}
for rom in sys.argv[1:3]:
    r=retro.Retro(retro.CORES['.sfc'],rom,os.path.dirname(out)); r.skip_film=False; r.flat=False; r.run(4375); st=out+'.state'; r.save_state(st); L={}
    for sc in range(0x2BB,0x300):
        r.load_state(st)
        for f in range(170):
            if f<60:
                r.poke(0xCA8,struct.pack('<H',sc))
                for s in (1,2,3): r.poke(0x1000+s*0xA0,[0x81])
            r.run(1)
        p=out+'.t.png'; r.frame_png(p); L[sc]=(r.wram()[0x24D0]==0x6B,Image.open(p).convert('RGB').copy())
    R[rom]=L
os.remove(p); os.remove(st); A,B=(R[x] for x in sys.argv[1:3]); bad=[]; S=[]
for sc in A:
    d=[y for y in range(150) if A[sc][1].crop((0,y,256,y+1)).tobytes()!=B[sc][1].crop((0,y,256,y+1)).tobytes()]
    if d: bad.append((hex(sc),d[0],d[-1],len(d)))
    if A[sc][0]!=B[sc][0]: print("window state differs in",hex(sc))
    S.append((sc,B[sc][1],bool(d)))
print("scenes",len(A),"with a battle window",sum(a for a,_ in A.values()),"- picture above the window differs in:",bad or "none")
C=9; im=Image.new('RGB',(C*260,(len(S)+C-1)//C*240)); d=ImageDraw.Draw(im)
for i,(s,p,c) in enumerate(S): im.paste(p,(i%C*260,i//C*240+14)); d.text((i%C*260+2,i//C*240+1),f"{s:x}"+("  DIFFERENT" if c else ""),fill='red' if c else 'white')
im.save(out)
