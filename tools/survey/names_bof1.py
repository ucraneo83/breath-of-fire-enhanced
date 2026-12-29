# Breath of Fire (I): lists of names, SNES beside GBA.
import sys,re,struct; sys.path.insert(0,"tools/survey")
from script_pair_bof1 import S,G,snes,N,P,Q
sc=lambda c:chr(c-32) if 0x81<=c<=0x9A else chr(c-128) if 0xC1<=c<=0xDA else chr(c) if 0x30<=c<=0x39 else {0x7F:" ",0x3C:".",0x2E:".",0x2D:"-",0x29:"'",0x3E:"!",0x25:",",0x3F:"?"}.get(c,"{%02X}"%c)
gc=lambda c:chr(c+23) if 0x2A<=c<=0x43 else chr(c+25) if 0x48<=c<=0x61 else chr(c+16) if 0x20<=c<=0x29 else {2:" ",0xEF:".",0x62:"'",0xF0:"-",0x45:"!",0x63:",",0x46:"?"}.get(c,"{%02X}"%c)
so=lambda o:"%02X:%04X"%(0x80|o>>15,0x8000|o&0x7FFF)
if __name__=="__main__":
    a=0x14DB00; L=[(m.start()+a,"".join(map(gc,m.group()))) for m in re.finditer(rb"[^\0]+",G[a:0x150300])]
    L=[(o,t) for o,t in L if "{" not in t and len(t)>1]; print("GBA words",len(L)); print(" ".join("%X:%s"%x if i%8==0 else x[1] for i,x in enumerate(L)))
    for a,b in ((0x13F000,0x13FC80),(0x5A400,0x5A480)): print(so(a),S[a:a+64].hex(" "))
    print("SNES A7:F000..",re.sub(r"(\{[0-9A-F]{2}\}){1,}","|","".join(map(sc,S[0x13F000:0x13FC80]))))
