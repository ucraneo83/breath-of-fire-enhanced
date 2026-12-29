import sys
from PIL import Image,ImageDraw,ImageFont
D=sys.argv[1]; F=lambda s:ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",s)
def sheet(out,title,rows):
    S=2; cw=256*S+16; ch=224*S+44; n=max(len(r[2]) for r in rows)
    im=Image.new('RGB',(n*cw+16,64+sum(ch+40 for _ in rows)),(24,24,28)); d=ImageDraw.Draw(im); d.text((16,14),title,font=F(32),fill='white'); y=64
    for lab,pre,sh in rows:
        d.text((16,y+4),lab,font=F(24),fill=(255,205,90)); y+=36
        for i,(t,cap) in enumerate(sh):
            p=Image.open(f"{D}/{pre}_{t:03d}.png"); p=p.resize((p.width*S,p.height*S),Image.NEAREST); x=16+i*cw
            im.paste(p,(x+(256*S-p.width)//2,y+(224*S-p.height)//2)); d.rectangle((x-1,y-1,x+256*S,y+224*S),outline=(80,80,90)); d.text((x+4,y+224*S+6),cap,font=F(20),fill=(220,220,225))
        y+=ch+4
    im.save(f"{D}/{out}"); print(out,im.size)
sheet("Breath of Fire - intro SNES vs GBA.png","Breath of Fire: opening, no buttons pressed",[
 ("SNES","bof1_snes",[(3,"Squaresoft logo"),(7,"Copyright text"),(20,"Ryu and the lightning"),(26,"Title")]),
 ("Game Boy Advance","bof1_gba",[(11,"Capcom logo"),(17,"Ryu"),(20,"Ryu and the lightning"),(29,"New title, blue flames")])])
sheet("Breath of Fire II - intro SNES vs GBA.png","Breath of Fire II: opening, no buttons pressed",[
 ("SNES","bof2_snes",[(7,"Capcom logo"),(12,"Title"),(65,"Demo: the office"),(80,"Demo: battle")]),
 ("Game Boy Advance","bof2_gba",[(9,"Capcom logo"),(32,"New title, orange flames"),(74,"Demo: the office"),(83,"Demo: battle, new menu and face")])])
