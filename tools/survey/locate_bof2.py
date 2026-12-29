"""Find where the documented BoF2 SNES tables live in the GBA ROM (read only)."""
import sys, re, collections
snes = open(sys.argv[1],'rb').read(); gba = open(sys.argv[2],'rb').read()
print("GBA header title:", gba[0xA0:0xB2])

def findall(h, n, cap=50):
    out=[]; i=h.find(n)
    while i>=0 and len(out)<cap: out.append(i); i=h.find(n,i+1)
    return out

# 1) named tables: does each record's 8-byte name occur in the GBA ROM, and at what stride?
def named(label, off, rec, cnt, nlen=8):
    pos=[]
    for i in range(cnt):
        n=snes[off+i*rec:off+i*rec+nlen]
        core=n.rstrip(b' \0\xff')
        if len(core)<4: continue
        hits=findall(gba,core)
        pos.append((i,n,hits))
    found=[p for p in pos if p[2]]
    print(f"\n[{label}] SNES names usable {len(pos)}, present in GBA {len(found)}")
    print("  first names:", [p[1] for p in pos[:4]])
    # vote for (base,stride)
    votes=collections.Counter()
    for (i,_,hi),(j,_,hj) in zip(found,found[1:]):
        for a in hi:
            for b in hj:
                d=b-a
                if d>0 and d%(j-i)==0 and 8<=d//(j-i)<=128:
                    s=d//(j-i); votes[(a-i*s,s)]+=1
    print("  best (base,stride):", [(hex(b),s,v) for (b,s),v in votes.most_common(4)])

named("enemy_stats",0x59000,32,200)
named("spell_info",0x584F0,16,84)
named("item_info",0x70000,16,256)
named("character_initial",0x87C,64,19,4)

# 2) raw tables: identical block present? otherwise longest identical windows
def raw(label, off, size, win=24):
    blk=snes[off:off+size]
    h=gba.find(blk)
    if h>=0: print(f"[{label}] IDENTICAL block at GBA {h:#x}"); return
    votes=collections.Counter(); n=0
    for k in range(0,size-win,win):
        w=blk[k:k+win]
        if len(set(w))<5: continue
        n+=1
        for p in findall(gba,w,4): votes[p-k]+=1
    print(f"[{label}] not identical; windows {n}, best alignments:",[(hex(b),v) for b,v in votes.most_common(4)])
for l,o,s,w in [("exp_table",0x56880,8*98*3,24),("stat_gain",0x571B0,8*98*4,24),("formations",0x57DF0,256*7,14),
  ("zone_formations",0x55668,512,8),("shaman_combo",0x58A61,168,21),("fusion_bonus",0x58B10,158*8,16),
  ("monster_drop",0x54B40,128,8),("chests",0x63D3A,160,10),("spell_learn",0x5AA00,224,10),("shops",0x3FAC0,246,10),
  ("text_dictionary",0x22D000,1330,12)]:
    raw(l,o,s,w)
