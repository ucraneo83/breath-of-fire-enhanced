import sys,re,collections
import numpy as np
s=open(sys.argv[1],'rb').read(); g=open(sys.argv[2],'rb').read()
def rel(h,w):
    a=np.frombuffer(h,np.uint8); d=(a[1:]-a[:-1]).astype(np.uint8).tobytes()
    k=bytes((w[i+1]-w[i])&255 for i in range(len(w)-1)); o=[];i=d.find(k)
    while i>=0: o.append((i,(h[i]-w[0])&255)); i=d.find(k,i+1)
    return o
for n,h in(('SNES',s),('GBA',g)):
    c=collections.Counter(); 
    for w in (b'dragon',b'please',b'nothing',b'village',b'strong',b'thank',b'princess',b'castle'):
        r=rel(h,w); c.update(x for _,x in r)
    print(n,"letter shift votes",c.most_common(4))
def decode(h,sh):
    # letters by voted shift; everything else a separator
    low={(ord('a')+i+sh)&255:chr(97+i) for i in range(26)}
    return low
def words(h,sh):
    low=decode(h,sh); T=''.join(low.get(c,' ') for c in h); return T
res={}
for n,h in(('SNES',s),('GBA',g)):
    c=collections.Counter()
    for w in (b'dragon',b'please',b'nothing',b'village',b'strong',b'thank',b'princess',b'castle'): c.update(x for _,x in rel(h,w))
    sh=c.most_common(1)[0][0]; T=words(h,sh); W=4096
    d=[o for o in range(0,len(h),W) if sum(ch!=' ' for ch in T[o:o+W])/W>.5 and len(re.findall(r'\b(?:the|you|to|and|of|is)\b',T[o:o+W]))>25]
    print(n,"shift",sh,"text pages",len(d),[hex(x) for x in d[:3]],'..',[hex(x) for x in d[-3:]])
    res[n]=[w for o in d for w in re.findall(r'[a-z]+',T[o:o+W])]
    print("  words",len(res[n]),"sample:",' '.join(res[n][2000:2045]))
a,b=res['SNES'],res['GBA']; N=4
gi=set(tuple(b[i:i+N]) for i in range(len(b)-N)); si=set(tuple(a[i:i+N]) for i in range(len(a)-N))
if si and gi: print("4-word runs of SNES text found in GBA: %.1f%%; of GBA found in SNES: %.1f%%"%(100*len(si&gi)/len(si),100*len(si&gi)/len(gi)))
