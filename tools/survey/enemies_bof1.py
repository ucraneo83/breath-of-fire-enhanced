"""BoF1: find the monster table on GBA by names (letters: small -25, capital -23), then the same numbers on SNES."""
import sys,struct,collections
s=open(sys.argv[1],'rb').read(); g=open(sys.argv[2],'rb').read()
enc=lambda w:bytes((ord(c)-25 if c.islower() else ord(c)-23 if c.isupper() else 2) for c in w)
dec=lambda b:''.join(chr(c+25) if 0x48<=c<=0x61 else chr(c+23) if 0x2A<=c<=0x43 else '.' if c==0 else '_' if c==2 else '?' for c in b)
def fa(h,k,cap=12):
    o=[];i=h.find(k)
    while i>=0 and len(o)<cap:o.append(i);i=h.find(k,i+1)
    return o
W=["Slime","Zombie","Spider","Creep","Beak","Flea","Bully","Gloom","Nautilus","Wraith","Horseman","Knight","Morteo","Pog","Squid","Mage","General","Zard","Cerl","Goda","Jade","Tyr","Myria","Sword","Herb","Dagger","Ryu","Nina","Bo","Karn","Gobi","Ox","Bleu","Mogu"]
for w in W:
    r=fa(g,enc(w)); 
    if r: print(w,[hex(x) for x in r][:8],"|",dec(g[r[0]-12:r[0]+28]))
raw=[w for w in W if fa(s,w.encode())]; print("plain ascii on SNES:",[(w,[hex(x) for x in fa(s,w.encode())][:4]) for w in raw])
