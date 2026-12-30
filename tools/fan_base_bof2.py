#!/usr/bin/env python3
"""fan_base_bof2.py <clean rom> <Breath of Fire 2 Retranslation (v1.2b).ips> <gba rom> <out rom> <out asm>: the ROM our Breath of Fire II patch
is built on: the user's clean ROM with the retranslation by Ryusui and d4s (docs/FAN-bof2.md). The files are the user's own; nothing of them is
kept in our files. The asm file holds what depends on them: the option and menu texts with our line added, two windows of the menu, and
the records of the six items only the GBA has. It is made at every build and never published."""
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from apply_ips import apply
from hashlib import sha1
clean,ips,gba=[open(p,"rb").read() for p in sys.argv[1:4]]
assert sha1(clean).hexdigest()=="1f7707e606b7e9fa8fb3908bbddfcb5dea93d776","not the clean USA ROM"
assert sha1(ips).hexdigest()=="bc516c23dab44b9eeb2c68ab2e4d784c7b4b1e8f","not the retranslation 1.2b"
B,_=apply(clean,ips); assert len(B)==0x400000
OLD=(0x98D4,0x9CB0)          # bank C0: the old window texts; the new ones are in bank C5 (the only reader, C0:9770, takes them from there)
tab=struct.unpack_from("<65H",B,0x9852); assert B[0x976A:0x976C]==b"\xA9\xC5" and min(tab)>=0xBC00
B[OLD[0]:OLD[1]]=bytes(OLD[1]-OLD[0])
assert not any(B[0x330000:0x380000]) and not any(B[0x5C600:0x5D000]) and not any(B[0x185A1:0x18621])
def text(i): o=0x50000+tab[i]; return bytes(B[o:B.index(0,o+3)])
opt,menu=text(6),text(19)
row=b"\x01\x02Dash\x01\x03Normal\x01\x03Auto"                                                      # in the empty line above Done
assert opt.count(b"\x02\x02\x01\x0B")==1; opt=opt.replace(b"\x02\x02\x01\x0B",b"\x02"+row+b"\x02\x01\x0B")
k=menu.rindex(b"\x02"); menu=menu[:k]+b"\x02Save"+menu[k:]                                         # above the last line
grey=text(60); assert grey.endswith(b"\x02Options\x02"); grey+=b"Save"                                           # the lines that cannot be chosen at a fishing or hunting place
win=lambda x:struct.unpack_from("<HBB",B,0x18440+x)
(mc,mw,mh),(fc,fw,fh)=win(0x58),win(0x54)
db=lambda b:"db "+",".join("$%02X"%c for c in b)
out=["; made by tools/fan_base_bof2.py from the user's ROMs and the user's patch; never publish",
 "org $C5C600",db(opt+b"\0"),"assert pc() <= $C5C700","org $C5C700",db(menu+b"\0"),"assert pc() <= $C5C780","org $C5C780",db(grey+b"\0"),"assert pc() <= $C5C800",
 "org $C185A4","MenuWindow: dw $%04X : db %d,%d"%(mc,mw,mh+2),"FigureBox: dw $%04X : db %d,%d"%(fc+0x80,fw,fh-2)]
# the six items: old record (C7:0000) and the retranslation's own, with a long name (F8:1910)
ITEMS={0x4F:("Marlin","Marlin",2000),0x59:("E-Bean","Energy Bean",None),0x5A:("M-Bean","Magic Bean",None),0xB0:("SoulArms","Soul Arms",None),0xB1:("SoulSprd","Soul Spread",None),0xB2:("SoulRobe","Soul Robe",None)}
rec=lambda i:bytes(B[0x381910+32*i:][:32])
assert rec(1)[:16]==bytes(B[0x70010:0x70020]) and not rec(0x4F)[16] and rec(6)[0:4]==b"Moon"
for i,(short,name,price) in ITEMS.items():
    g=gba[0x2846F0+16*i:][:8]; r=short.encode().ljust(8,b"\0")+(struct.pack("<H",price) if price else g[:2])+g[2:8]; assert len(r)==16 and len(name)<=16
    if i==0x4F: r=r[:10]+rec(6)[10:12]+r[12:]                                                       # the description of the Moon Drop: it does the same
    out+=["org $%06X : %s"%(0xC70000+16*i,db(r)),"org $%06X : %s"%(0xF81910+32*i,db(r+name.encode().ljust(16,b"\0")))]
# their descriptions (our own words) in five of the 187 numbers without a text: bank at CC:FFFF - number, address at E2:E000 + 2 * number
TEXT={0x920:"Raises maximum HP by 30.",0x921:"Raises maximum AP by 30.",0x922:"A weapon of the soul.",0x923:"A weapon of the soul.",0x924:"Armor of the soul."}
adr=lambda n:(B[0xCFFFF-n],struct.unpack_from("<H",B,0x22E000+2*n)[0]); assert len({adr(n) for n in (*TEXT,0x91F,0x925)})==1
pos=0xF000
for n,t in TEXT.items():
    c=t.encode().replace(b" ",b"\xFF")+b"\x01"; out+=["org $%06X : db $F5"%(0xCCFFFF-n),"org $%06X : dw $%04X"%(0xE2E000+2*n,pos),"org $F5%04X : %s"%(pos,db(c))]; pos+=len(c)
open(sys.argv[4],"wb").write(B); open(sys.argv[5],"w").write("\n".join(out)+"\n")
print("base",hex(len(B)),"| menu window",hex(mc),mw,mh,"| figure",hex(fc),fw,fh,"| items' descriptions",[hex(struct.unpack_from("<H",gba,0x2846F2+16*i)[0]) for i in ITEMS])
