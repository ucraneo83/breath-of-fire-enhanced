import sys,struct,collections
s=open(sys.argv[1],'rb').read(); g=open(sys.argv[2],'rb').read()
dec=lambda b:''.join(chr(c+25) if 0x48<=c<=0x61 else chr(c+23) if 0x2A<=c<=0x43 else '.' if c==0 else '_' if c==2 else '?' for c in b)
w=lambda o:struct.unpack_from('<I',g,o)[0]
# start of the name list: go back over short zero-ended strings
a=0x14E119
while True:
    p=a-2
    while g[p]!=0 and a-p<12: p-=1
    if a-p>=12 or not all(0x1A<=c<=0x70 for c in g[p+1:a-1]): break
    a=p+1
names=[];o=a
while len(names)<400:
    e=g.find(b'\0',o)
    if e-o>10 or e==o: break
    names.append((o,dec(g[o:e]))); o=e+1
print("list starts",hex(a),"names",len(names),[n for _,n in names[:14]],"..",[n for _,n in names[-4:]],"ends",hex(o))
st={o:i for i,(o,_) in enumerate(names)}
# pointers to them
pt=[(o,st[w(o)-0x08000000]) for o in range(0,len(g)-3,4) if w(o)-0x08000000 in st]
print("pointers to names:",len(pt)); d=collections.Counter(b[0]-a_[0] for a_,b in zip(pt,pt[1:])); print("distances",d.most_common(5)); print("first",[(hex(o),names[i][1]) for o,i in pt[:6]])
if pt:
    st_=d.most_common(1)[0][0]; run=[p for p in pt]; b=run[0][0]; print("record around the first pointer, 3 records:"); [print("  ",hex(b+k*st_),names[run[k][1]][1],g[b+k*st_:b+(k+1)*st_].hex(' ')) for k in range(6)]
