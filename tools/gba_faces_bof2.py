"""BoF2 GBA battle faces: 32x32 at 0x384DB0 (0x200 each), 16x28 at 0x3835B0 (0x100 each), palettes at 0x387DB0 (0x20 each).
usage: gba_faces_bof2.py <gba rom> <sheet.png> [count]   (as a module: big(rom,i), small(rom,i), palette(rom,i))"""
import struct,sys
def palette(rom,i): return struct.unpack_from("<16H",rom,0x387DB0+i*32)
def px(rom,o,w,h): return [[(rom[o+(y//8*w+x//8)*32+y%8*4+x%8//2]>>(4*(x&1)))&15 for x in range(w*8)] for y in range(h*8)]
big=lambda rom,i: px(rom,0x384DB0+i*0x200,4,4)
small=lambda rom,i: px(rom,0x3835B0+i*0x100,2,4)
rgb=lambda c: tuple((c>>s&31)*255//31 for s in(0,5,10))
if __name__=="__main__":
    from PIL import Image,ImageDraw
    rom=open(sys.argv[1],"rb").read(); n=int(sys.argv[3]) if len(sys.argv)>3 else 24; C=12
    S=Image.new("RGB",(C*110+6,(n+C-1)//C*122+4),(30,30,34)); d=ImageDraw.Draw(S)
    for i in range(n):
        p=[rgb(c) for c in palette(rom,i)]; x,y=6+i%C*110,4+i//C*122; d.text((x,y),str(i),fill="white")
        for g,w,h,dx in((big(rom,i),32,32,0),(small(rom,i),16,32,68)):
            im=Image.new("RGB",(w,h),(70,70,90)); [im.putpixel((a,b),p[g[b][a]]) for b in range(h) for a in range(w) if g[b][a]]; S.paste(im.resize((w*2,h*2),0),(x+dx,y+14))
    S.save(sys.argv[2])
