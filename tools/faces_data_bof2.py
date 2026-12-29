"""BoF2 battle faces for the SNES: every pair of the 24 GBA faces in one palette (made at build time from the user's GBA ROM).
usage: faces_data_bof2.py <gba rom> <out.bin> [sheet.png]
Pair (lo<hi) is number hi*(hi-1)/2+lo, 512 bytes: 16 colours (1-15 the two faces), 6 tiles of lo, 6 of hi (15 x 23 dots of
the GBA's small face, from its third line; no frame: it took a dot on every side and hid the face)."""
import sys,os,struct,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import gba_faces_bof2 as F
from PIL import Image
rom=open(sys.argv[1],"rb").read(); N=24; W,H=16,24
def face(i):
    p=F.palette(rom,i); g=F.small(rom,i)[2:26]; return [[p[c]&0x7FFF for c in r] for r in g]
faces=[face(i) for i in range(N)]
c3=lambda c:(c&31,c>>5&31,c>>10&31)
def pair(a,b):
    inner=[faces[k][y][x] for k in(a,b) for y in range(H) for x in range(W)]
    n=collections.Counter(inner); w=[c for c,k in n.items() for _ in range(max(1,round(k**.45)))]      # rare colours (eyes) count for more
    im=Image.new("RGB",(len(w),1)); im.putdata([tuple(v*8+4 for v in c3(c)) for c in w])
    q=im.quantize(15,method=Image.Quantize.MEDIANCUT,kmeans=6,dither=Image.Dither.NONE); pl=(q.getpalette()+[0]*45)[:45]
    pal=[min(31,pl[k*3]//8)|min(31,pl[k*3+1]//8)<<5|min(31,pl[k*3+2]//8)<<10 for k in range(15)]
    near={c:min(range(15),key=lambda k:sum(f*(x-y)**2 for f,x,y in zip((3,4,2),c3(c),c3(pal[k])))) for c in n}
    idx=[near[c] for c in inner]; pal=[0]+pal
    out=[]; n=W*H
    for k in(0,1):
        out.append([[1+idx[k*n+y*W+x] if y<H-1 and x<W-1 else 0 for x in range(W)] for y in range(H)])      # last line and column: nothing there, black, so faces and bars do not touch
    return pal,out
def tiles(px):
    r=b""
    for cy in range(H//8):
        for cx in range(W//8):
            t=[px[cy*8+y][cx*8:cx*8+8] for y in range(8)]
            r+=bytes(sum((t[y][x]>>p&1)<<7-x for x in range(8)) for base in(0,2) for y in range(8) for p in(base,base+1))
    return r
D=b""; keep={}
for hi in range(1,N):
    for lo in range(hi):
        pal,px=pair(lo,hi); e=struct.pack("<16H",*pal)+tiles(px[0])+tiles(px[1]); D+=e+bytes(512-len(e)); keep[lo,hi]=(pal,px)
open(sys.argv[2],"wb").write(D); print("pairs",len(keep),"bytes",hex(len(D)))
if len(sys.argv)>3:
    S=Image.new("RGB",(12*76,4*56),(40,0,24)); show=[(0,3),(1,2),(4,5),(6,7),(8,9),(10,11),(12,13),(14,15),(16,17),(18,19),(20,21),(22,23)]
    for n,(a,b) in enumerate(show):
        pal,px=keep[a,b]
        for k in(0,1):
            im=Image.new("RGB",(W,H)); [im.putpixel((x,y),tuple(v*255//31 for v in c3(pal[px[k][y][x]]))) for y in range(H) for x in range(W)]
            S.paste(im.resize((32,48),0),(n%12*76+4+k*34,4)); org=Image.new("RGB",(W,H)); i=(a,b)[k]; [org.putpixel((x,y),tuple(v*255//31 for v in c3(faces[i][y][x]))) for y in range(H) for x in range(W)]; S.paste(org.resize((32,48),0),(n%12*76+4+k*34,60))
    S=S.crop((0,0,912,112)); S.resize((1824,224),0).save(sys.argv[3])
