"""menu_text_gba.py <gba rom> <capital offset> <from-to>... | find <word>...: text of the BoF GBA versions (small letters: ASCII - 25)"""
import sys,re
g=open(sys.argv[1],"rb").read(); cap=int(sys.argv[2])
def ch(c):
    if 0x48<=c<=0x61: return chr(c+25)
    if 0x41-cap<=c<=0x5A-cap: return chr(c+cap)
    return {0:"|",2:" "}.get(c,"~" if c<0xF0 else "^")
dec=lambda b:"".join(ch(c) for c in b)
enc=lambda w:bytes(ord(c)-25 if c.islower() else ord(c)-cap if c.isupper() else 2 for c in w)
if sys.argv[3]=="find":
    for w in sys.argv[4:]:
        r=[m.start() for m in re.finditer(re.escape(enc(w)),g)]; print("%-8s %d"%(w,len(r)),["%06X:%s"%(o,dec(g[max(0,o-12):o+40])) for o in r[:6]])
else:
    for a in sys.argv[3:]:
        x,y=[int(v,16) for v in a.split("-")]; print("%06X"%x,re.sub(r"\|{2,}","||",dec(g[x:y])))
