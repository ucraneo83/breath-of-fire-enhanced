"""The ENHANCED ribbon under the title logos: white capitals, black to blue and back, a white edge.
Our own drawing, the same as the ULTIMATE ribbon of FF1/4/5/6 Ultimate (letters E, A from there; N, H, C, D new).
usage: mk_ribbon.py <letters.txt> <preview.png> [logo.png x y]"""
import sys
from PIL import Image
WORD="ENHANCED"; W,H,GAP=176,24,6; SH=26
def letters(f):
    d,k={},None
    for l in open(f).read().splitlines():
        if len(l)==1 and l.isalpha(): k=d.setdefault(l,[])
        elif l.strip(): k.append(l)
    for c,r in d.items(): assert len(r)==13 and len({len(x) for x in r})==1,(c,len(r),[len(x) for x in r])
    return d
def picture(f):
    font=letters(f); p=[[None]*W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            d=min(x,W-1-x)/(W/2-1); p[y][x]="w" if y in(0,H-1) or x in(0,W-1) else min(SH-1,int(d*SH))
    total=sum(len(font[c][0]) for c in WORD)+GAP*(len(WORD)-1); assert total<=W-10,total; x=(W-total)//2
    for c in WORD:
        for ink,by in(("k",1),("w",0)):
            for dy,l in enumerate(font[c]):
                for dx,v in enumerate(l):
                    if v=="#": p[5+dy+by][x+dx+by]=ink
        x+=len(font[c][0])+GAP
    return p,total
rgb=lambda v:(255,)*3 if v=="w" else (0,)*3 if v=="k" else tuple(int(m*v/(SH-1)+.5)*255//31 for m in(3,12,27))
if __name__=="__main__":
    p,t=picture(sys.argv[1]); im=Image.new("RGB",(W,H)); [im.putpixel((x,y),rgb(p[y][x])) for y in range(H) for x in range(W)]
    if len(sys.argv)>3:
        b=Image.open(sys.argv[3]).convert("RGB"); b.paste(im,(int(sys.argv[4]),int(sys.argv[5]))); im=b
    im.resize((im.width*3,im.height*3),0).save(sys.argv[2]); print("word",t,"of",W)
