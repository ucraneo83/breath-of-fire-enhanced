"""BoF1: find record tables shared by both ROMs, then GBA code that scales a loaded value (x2, x3)."""
import sys,struct,collections
s=open(sys.argv[1],'rb').read(); g=open(sys.argv[2],'rb').read(); h=lambda o:struct.unpack_from('<H',g,o)[0]
def pat(o,mul):
    # ldrh a,[p]; lsls b,a,#1; (adds b,b,a;) strh b,[p]
    a=h(o)
    if a&0xF800!=0x8800: return False
    rd=a&7; rb=(a>>3)&7; off=a&0x7C0
    b=h(o+2)
    if b&0xFFC0!=0x0040 or (b>>3)&7!=rd: return False
    rx=b&7; c=h(o+4)
    if mul==2: return c==(0x8000|off|(rb<<3)|rx)
    return c in((0x1800|(rd<<6)|(rx<<3)|rx),(0x1800|(rx<<6)|(rd<<3)|rx)) and h(o+6)==(0x8000|off|(rb<<3)|rx)
end=0x100000
for m in (2,3): print(f"x{m} in place:",[hex(0x08000000+o) for o in range(0,end,2) if pat(o,m)])
