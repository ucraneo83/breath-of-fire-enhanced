"""BoF2: pictures of the closing texts (cast) of some chapters. usage: show_cast_bof2.py <rom> <out png> <chapter,...>     (0 = prologue .. 16)
The opening's scene program is switched to the closing texts ($0C8C = 10, step 6); before the text is drawn the chapter is chosen."""
import sys,os
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image
rom,out=sys.argv[1:3]; L=[int(x) for x in sys.argv[3].split(",")]; d=os.path.dirname(out); os.path.exists(out) and os.remove(out)
r=retro.Retro(retro.CORES['.sfc'],rom,d); r.skip_film=False; r.flat=False; r.run(700)
for a in range(0x1DE0,0x1DF0): r.poke(a,[0])
r.poke(0xC8C,[0x0A,6,0,1,0])
while r.wram()[0xC8E]!=7: r.run(5)
r.run(60); r.save_state(f"{d}/cast.state"); S=[]
for k in L:
    r.load_state(f"{d}/cast.state"); r.run(1); r.poke(0x1DE0,[2*k]); seen=0
    for t in range(200):                    # state 8 of the text = shown; a new page starts when it has been left
        r.run(10); w=r.wram()
        if w[0x1DE2]==8 and not seen: r.run(30); r.frame_png(f"{d}/x.png"); S.append(Image.open(f"{d}/x.png").convert('RGB').copy()); seen=1; last=w[0x1DE3]==0
        elif w[0x1DE2]!=8:
            if seen and last: break
            seen=0
im=Image.new('RGB',(5*260,(len(S)+4)//5*228),(60,60,64)); [im.paste(q,(i%5*260,i//5*228)) for i,q in enumerate(S)]; im.save(out); print("pages",len(S))
