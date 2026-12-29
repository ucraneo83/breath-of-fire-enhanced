"""Every frame of a played four-member battle: is the window's frame whole? usage: window_check_bof2.py <rom> <frames> [keys, one a 40 frames]"""
import sys,os
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
rom,N=sys.argv[1],int(sys.argv[2]); keys=sys.argv[3] if len(sys.argv)>3 else 'a'; M=dict(a='a',b='b',u='up',d='down',l='left',r='right')
r=retro.Retro(retro.CORES['.sfc'],rom,'build/t'); r.skip_film=False; r.flat=False; r.run(4380)
while r.count<4470:
    if r.count<4432:
        for s in (1,2,3): r.poke(0x1000+s*0xA0,[0x81])
    r.run(1)
r.poke(0x50,[0]); r.run(40); bad=[]
for t in range(N):
    k=M.get(keys[min(t//40,len(keys)-1)]); r.held={retro.BUTTONS[k]} if k and t%40<5 else set(); r.run(1); d,w,h,p=r.frame
    px=lambda x,y:int.from_bytes(d[y*p+x*2:y*p+x*2+2],'little') if r.fmt!=1 else int.from_bytes(d[y*p+x*4:y*p+x*4+4],'little')
    top,bot=px(100,152),px(100,214); ok=top==bot and top not in(0,) and px(100,216)==0 and px(9,180)!=0
    if not ok: bad.append(t)
print(os.path.basename(rom),"frames",N,"with a broken window:",len(bad),bad[:20])
