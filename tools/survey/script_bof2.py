import sys,json,re,collections
g=open(sys.argv[2],'rb').read(); J=sys.argv[1]
recs=[json.loads(l) for l in open(J,encoding='utf-8')]
print("SNES record keys:",list(recs[0].keys())); r=recs[700]; print({k:(str(v)[:200]) for k,v in r.items()})
def ch(c):
    if 0x48<=c<=0x61: return chr(c+25)
    if 0x2A<=c<=0x43: return chr(c+23)
    if c in(2,3,9,0x0d): return ' '
    return {0x62:"'",0x63:'.'}.get(c,' ')
T=''.join(ch(c) for c in g)
# text regions: dense letters+spaces
W=4096; dens=[(o,sum(0x48<=c<=0x61 or c==2 for c in g[o:o+W])/W) for o in range(0,len(g),W)]
reg=[];
for o,d in dens:
    if d>.6:
        if reg and reg[-1][1]==o: reg[-1][1]=o+W
        else: reg.append([o,o+W])
print("GBA dense text regions:",[(hex(a),hex(b)) for a,b in reg])
words=lambda s:re.findall(r"[a-z]+",s.lower().replace("'",""))
gw=words(T[min(a for a,_ in reg)-W:max(b for _,b in reg)+W]); print("GBA words",len(gw))
key=next(k for k in ('text','decoded','rendered','string') if k in r); 
sm=[(x.get('id',i),words(re.sub(r"[\[<{][^\]>}]*[\]>}]"," ",x[key]))) for i,x in enumerate(recs)]
N=4; gi=collections.defaultdict(list)
for i in range(len(gw)-N): gi[tuple(gw[i:i+N])].append(i)
tot=hit=0; full=part=none=0; miss=[]
for i,w in sm:
    if len(w)<8: continue
    gr=[tuple(w[k:k+N]) for k in range(len(w)-N+1)]; h=sum(x in gi for x in gr); tot+=len(gr); hit+=h; f=h/len(gr)
    if f>.95: full+=1
    elif f>.3: part+=1
    else: none+=1
    miss.append((f,i,w))
n=full+part+none; print(f"messages of 8+ words: {n}; same wording {full} ({100*full//n}%), partly changed {part} ({100*part//n}%), different {none} ({100*none//n}%); 4-word runs kept {100*hit/tot:.1f}%")
import random; random.seed(3)
for lab,lo,hi in (("PART",.3,.95),("DIFF",-1,.3)):
    c=[m for m in miss if lo<m[0]<=hi]; print("\n",lab)
    for f,i,w in random.sample(c,min(6,len(c))):
        hs=[p-k for k in range(len(w)-N+1) for p in gi.get(tuple(w[k:k+N]),[])[:3]]
        at=collections.Counter(hs).most_common(1); print(f" #{i} {f:.2f} SNES: {' '.join(w)[:230]}"); 
        if at: a=max(0,at[0][0]); print("          GBA : "+' '.join(gw[a:a+len(w)+6])[:230])
