# Finds the message table of the GBA's Breath of Fire II: where the text lies and what points at it.
import sys,re,struct,json,collections
G=open(sys.argv[1],'rb').read(); J=[json.loads(l) for l in open(sys.argv[2],encoding='utf-8')]
enc=lambda s:bytes(ord(c)-25 if 'a'<=c<='z' else ord(c)-23 if 'A'<=c<='Z' else 2 for c in s)
for w in ("October","enough","Praise","must become","Nap","Give yourself"):
    print(w,[hex(m.start()) for m in re.finditer(re.escape(enc(w)),G)][:8])
o=G.find(enc("October")); print("around the first message:",G[o-24:o+120].hex(" "))
for o in (int(x,16) for x in sys.argv[3:]): print(hex(o),G[o:o+160].hex(" "))
