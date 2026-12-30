"""Plays Breath of Fire (SNES) by script: walks by the game's own map and rules, reads its messages, keeps every button in a movie.
Needs build/bof1.sfc and numpy. States and the map of the world go to build/play (never commit). See docs/CLOUD-HANDOFF.md, stage 3.
To go on from the recording: python3 tools/emu/replay_bof1.py tools/emu/movies/bof1.json.gz save now     then in Python
  from play_bof1 import *; g=Game("now"); g.go(0x88); print(g.explore(20)); g.save("next")
  go: to an area by all doors, trapdoors and panels known; explore: every room, chest and person; use_item, lead, until_phase: see below
Help it gives itself, all of it by writing to work RAM and all of it in the movie: no chance battles ($1091), enemies at 1 HP, heroes
kept at 999 HP in battle and set back afterwards, text speed fast; no HP help against enemies with $FFxx HP, which the story wants to win."""
import sys,os,struct,json,collections
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); REPO=os.environ.get("BOF_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,REPO+"/tools/emu")
import retro
ROM=REPO+"/build/bof1.sfc"; D=open(ROM,"rb").read(); DIR=os.environ.get("BOF_STATES",REPO+"/build/play"); os.makedirs(DIR,exist_ok=True)
F=lambda b,a:((b&0x7F)<<15)|(a&0x7FFF); ru=lambda o:D[o]|D[o+1]<<8; u=lambda w,o:w[o]|w[o+1]<<8
OPS={3:1,7:1,8:1,9:1,0xA:1,0xB:1,0xC:1,0xD:1}
DIRS={"up":(0,-16),"down":(0,16),"left":(-16,0),"right":(16,0)}
# two-way doors, 8A:FDBD
def doors():
    o=F(0x8A,0xFDBD); L=[]
    for i in range(ru(o)):
        a,x,y,b,p,q=[ru(o+2+12*i+2*k) for k in range(6)]
        if not a&0x8000: L.append((a,x&0xFFF0,y&0xFFF0,b&0x7FFF,p&0xFFF0,q&0xFFF0))
        if not b&0x8000: L.append((b,p&0xFFF0,q&0xFFF0,a&0x7FFF,x&0xFFF0,y&0xFFF0))
    return L
DOORS=doors()
DB=F(0x8C,0xB400)
def dic(k):
    o=DB+ru(DB+2*k); e=o
    while D[e]!=3: e+=1
    return D[o:e]
SIGN={0x3C:".",0x2E:"...",0x7F:" ",2:" ",4:" / ",5:" // ",0xFF:" ",0x3E:"!",0x25:",",0x29:"'",0x3D:"?"}
def text(n):
    if n>=0x700: n-=0x100
    o=F(0xB0,0x8000)+3*n; o=F(D[o+2],ru(o)); s=""
    q=[]
    for _ in range(1500):
        c=D[o]; o+=1
        if c==1: break
        if c==3: q+=list(dic(D[o])); o+=1; continue
        if c in OPS: q.append(f"<{c:X}:{D[o]:X}>"); o+=1; continue
        q.append(c)
    for c in q: s+=c if isinstance(c,str) else SIGN.get(c) or (chr(c-32) if 0x81<=c<=0x9A else chr(c-128) if 0xC1<=c<=0xDA else chr(c) if 0x20<=c<0x7B else f"[{c:X}]")
    return " ".join(s.split())
PTR={}
for _n in range(1792): _o=F(0xB0,0x8000)+3*_n; PTR.setdefault(bytes(D[_o:_o+3]),_n)
import ctypes as C
NAME=[D[0x5A000+m*31:0x5A000+m*31+8] for m in range(128)]
MON=[''.join(chr(c-32) if 0x81<=c<=0x9A else chr(c-128) if 0xC1<=c<=0xDA else '.' for c in n if c) for n in NAME]
WORLD=None
def island(x,y,extra=()):
    """the piece of the world map one can walk over from this place: its number; doors are walls"""
    global WORLD
    if WORLD is None:
        import numpy as np
        if not os.path.exists(DIR+"/world.npy"):                                 # never surveyed yet: takes it for one piece
            SHORE[tuple(sorted(extra)),1]={(q[0],q[1]) for q in GATES[0]}; return 1
        WORLD=np.load(DIR+"/world.npy")
    k=(tuple(sorted(extra)),x>>4,y>>4)
    if k in PIECES: return PIECES[k]
    for d,e in ((0,1),(0,-1),(1,0),(-1,0)):
        q=(k[0],k[1]+d,k[2]+e)
        if q in PIECES: PIECES[k]=PIECES[q]; return PIECES[k]
    ok={0,2,6,7,8,10,11,12,13,14}|set(extra); G={(p>>4,q>>4) for p,q,*_ in GATES[0]}; L=[(x>>4,y>>4)]; seen={L[0]}; n=len(PIECES)+1
    while L:
        p=L.pop()
        for d,e in ((1,0),(-1,0),(0,1),(0,-1)):
            q=((p[0]+d)&511,(p[1]+e)&511)
            if q in seen or WORLD[q[1],q[0]]&15 not in ok: continue
            seen.add(q)
            if q not in G: L.append(q)
    for q in seen:
        if q not in G or q==(x>>4,y>>4): PIECES[k[0],q[0],q[1]]=n
    for p,q,*_ in GATES[0]:
        if (p>>4,q>>4) in seen: SHORE.setdefault((k[0],n),set()).add((p,q))
    return n
SHORE={}
KIN={}
def kin(a):
    """areas that take each other's place as the story goes on: the same way out"""
    return {b for b in EDGE if EDGE[b]==EDGE.get(a) and EDGE[b][2]&0x7FFF==0}|{a}
SHOP=set(range(1560,1564))|{456}
class Fast(retro.Retro):
    """no picture or sound is made unless `see` is set: many times faster"""
    see=False
    def _audio(s,data,frames): return frames
    def _env(s,cmd,data):
        if cmd&0xFFFF==47 and data: C.cast(data,C.POINTER(C.c_int))[0]=3 if s.see else 0; return True
        return super()._env(cmd,data)
class Game:
    def __init__(s,name=None,quiet=False):
        s.r=Fast(retro.CORES['.sfc'],ROM,DIR); s.r.skip_film=False; s.r.flat=False; s.movie=[]; s.w=(C.c_ubyte*0x20000).from_address(s.r.lib.retro_get_memory_data(2)); s.quiet=quiet; s.msg=None; s.said=set(); s.exits={}; s.comp={}; s.bad={}; s.holes={}; s.closed=set(); s.help=True; s.log=[]
        if name: s.load(name)
    # movie: [buttons, frames] or ["poke", addr, hex]
    def run(s,n=1,*b):
        k="+".join(b); s.r.held={retro.BUTTONS[x] for x in b}
        for _ in range(n):
            s.r.run(1)
            if s.movie and s.movie[-1][0]==k: s.movie[-1][1]+=1
            else: s.movie.append([k,1])
            s.watch()
        s.r.held=set()
    def poke(s,a,b): s.r.poke(a,bytes(b)); s.movie.append(["poke",a,bytes(b).hex()])
    def watch(s):
        w=s.w; m=bytes(w[0xF42:0xF45]); n=PTR.get(m)
        if n is not None and n!=s.msg: s.msg=n; s.log.append(n); (s.quiet or n in s.said) or print(f"   [{n}] {text(n)[:300]}"); s.said.add(n)
        if s.help and s.r.count%4==0: s.assist(w)
    def assist(s,w):
        if w[0x500A] and w[0xFFF0]==73 and w[0x1001]: s.poke(0x500A,[0])          # the option text speed: fast
        if w[0x1091]<0x40 and w[0x1000] and w[0x1001]: s.poke(0x1091,[0xF0])      # as after a Smoke: no chance battles
        F_=s.foes()
        if F_:
            if not s.fight: s.fight=True; s.quiet or print("   ** battle:",[(MON[w[a+0xE]],u(w,a+0x4E)) for a in F_],"area",hex(s.area))
            for a in F_:
                h=u(w,a+0x4E)
                if 1<h<0xFF00: s.poke(a+0x4E,[1,0])                               # the enemies' HP
            if s.lose or any(u(w,a+0x4E)>=0xFF00 for a in F_):                        # the story wants this one lost
                for a in range(0x1000,0x1500,0xA0):
                    if w[a] and u(w,a+0x4E)>u(w,a+0x4C): s.poke(a+0x4E,bytes(w[a+0x4C:a+0x4E]))
            else:
              for a in range(0x1000,0x1500,0xA0):
                if w[a] and u(w,a+0x4E)<900: s.poke(a+0x4E,[0xE7,3])               # the heroes' HP
        elif s.fight:
            s.fight=False; s.quiet or print("   ** battle over")
            for a in range(0x1000,0x1500,0xA0):
                if w[a] and u(w,a+0x4E)>u(w,a+0x4C): s.poke(a+0x4E,bytes(w[a+0x4C:a+0x4E]))
    surveyed=None; lose=False; trace=False; fight=False; danger=(0x25,0x4A); wild=()                  # wild: kinds of land the leader can cross besides
    def foes(s):
        w=s.w; return [a for a in range(0x1580,0x1580+0xA0*8,0xA0) if w[a] and w[a+0xE]<128 and bytes(w[a+0x40:a+0x48])==NAME[w[a+0xE]]]
    def save(s,name): s.r.save_state(f"{DIR}/{name}.state"); json.dump(s.movie,open(f"{DIR}/{name}.json","w")); json.dump([sorted(s.said),[[list(a),list(b)] for a,b in s.exits.items()]],open(f"{DIR}/{name}.know","w"))
    def load(s,name):
        s.r.run(2); s.r.load_state(f"{DIR}/{name}.state"); s.movie=json.load(open(f"{DIR}/{name}.json")); s.msg=PTR.get(bytes(s.w[0xF42:0xF45]))
        if os.path.exists(f"{DIR}/{name}.know"): a,b=json.load(open(f"{DIR}/{name}.know")); s.said=set(a); s.exits={tuple(x):tuple(y) for x,y in b}
    def keep(s,name):
        import pickle; pickle.dump((s.comp,s.holes,s.closed,s.bad,s.land),open(f"{DIR}/{name}.maps","wb"))
    def recall(s,name):
        import pickle
        if os.path.exists(f"{DIR}/{name}.maps"): s.comp,s.holes,s.closed,s.bad,s.land=(pickle.load(open(f"{DIR}/{name}.maps","rb"))+({},))[:5]
    def shot(s,p=DIR+"/x.png"): s.r.see=True; s.run(2); s.r.see=False; s.r.frame_png(p); return p
    area=property(lambda s:u(s.w,0xC8E)); pos=property(lambda s:(u(s.w,0x1006),u(s.w,0x1009))); kind=property(lambda s:s.w[0xC90])
    def flag(s,n): return bool(s.w[0x5480+(n>>3)]&ru(F(0x81,0x9AC2)+2*(n&7))) if 0 else bool(D and s.w[0x5480+(n>>3)]&D[F(0x81,0x9AC2)+(n&7)])
    # the terrain of a place, 8F:F964
    def terrain(s,x,y):
        w=s.w; sub=(x>>4&1)|(y>>4&1)<<1
        if w[0xDE7]: b=D[F(0x81,0x9A26)+((x>>8&3)+4*(y>>8&3)+u(w,0xDFC))]
        else: b=w[0x8000+((y&0xFF00)>>3)+(x>>8&0x1F)]
        i=(b<<6)+(x>>5&7)+(y>>5&7)*8; base=s.lg(0x88); t=s.rd(base+i); m=u(w,0x8E); st=u(w,0x91); bit=ru(F(0x81,0xFF48)+2*(i&7)) or 0x80>>(i&7)
        for k in range(3):
            if s.rd(base+m+(i>>3)+k*st)&bit: t|=0x100<<k
        q=t*4+sub; return w[0x5500+(s.rd(s.lg(0x8B)+q)|w[0xC000+q]<<8)]
    def lg(s,a): return s.w[a]|s.w[a+1]<<8|s.w[a+2]<<16
    def rd(s,a):
        b=a>>16; return s.w[a&0x1FFFF] if b in(0x7E,0x7F) else D[F(b,a&0xFFFF)]
    def people(s):
        w=s.w; L=[]
        for i in range(w[0xF5]):
            a=0x1580+0x40*i
            if w[a]: L.append((u(w,a+6)&0xFFF0,u(w,a+9)&0xFFF0,w[a+0xF],i))
        return L
    # may one step from terrain `now` (flags fl = $1081) onto terrain t? 8F:EA7F
    def ok(s,t,now,fl):
        if t>=0x80: return False
        i=t&0x1F if (t&0x1F) in(0x10,0x11,0x12) else t&0xF; k=s.kind; m=s.w[0x5030]; fly,sea=m&2,m&4
        if k==2: i=1 if i in(1,3,4,5,10,12,13,14,15) and t<0x10 and D[F(0x8F,0xF8CB)+2*i]==0xEB else i
        a=ru(F(0x8F,ru(F(0x8F,0xEAA8)+2*k)+4 if k else 0xEAB6)+2*i) if k!=0 else ru(F(0x8F,0xEAB6)+2*i)
        L=fl&1
        return {0xEADC:True,0xEADE:bool(fly),0xEAE8:bool(fly) or now!=6 and s.area!=0x11F,0xEB0A:bool(fly),0xEB14:bool(fly) or s.w[0x100E]==1,0xEB33:bool(fly) or now!=2,0xEB43:bool(fly),
         0xEB7B:not fl&0x11,0xEB91:False,0xEB81:True,0xEB93:now==0xB or bool(fl&1),0xEB83:now==0xB or bool(fl&0x10),
         0xEBCB:True,0xEBCD:False,0xEBCF:now!=6,0xEBD7:now!=2,
         0xEC09:not L,0xEC44:False,0xEC11:not L and now!=6,0xEC0F:True,0xEC1F:now==0xD or bool(L),0xEC2D:not L and now!=2,0xEC3B:not s.w[0xDE7]&2,0xEC46:False}.get(a,False)
    def level(s,now,fl):
        """the flags $1081 on this ground, 87:A756: 1 = on ladders and planks, $10 = below"""
        if s.kind==3: return 1 if now==5 else 0
        if s.kind==1: return 1 if now==5 else 0x10 if now==12 else 2 if now==4 else fl if 6<=now<=9 else 0
        return fl
    def busy(s): w=s.w; x,y=s.pos; return bool(w[0x1082]&4 or w[0xC8A] or w[0xF4B]&~4 or s.fight or 3850<x<4080 and 12050<y<12250)      # the last: the battle's own place
    def path(s,goal,avoid=(),limit=250000,people=True,box=9000,things=True):
        """steps to the first place where goal(x,y) is true"""
        P=({(a,b) for a,b,_,_ in s.people()} if people else set())|(s.blocks() if things else set()); p0=(s.pos[0]&0xFFF0,s.pos[1]&0xFFF0); fl=s.w[0x1081]; T={}; pits=s.pits(); slide=SLIDES.get(s.area,())
        def ter(p):
            if p not in T: T[p]=s.terrain(*p)
            return T[p]
        Q=collections.deque([p0]); prev={p0:None}
        while Q and len(prev)<limit:
            p=Q.popleft()
            if goal(*p) and p!=p0 or goal(*p) and p==p0:
                r=[]
                while prev[p]: p,d=prev[p]; r.append(d)
                return r[::-1]
            if p!=p0 and p in pits: continue
            if p!=p0 and (s.kind in(1,2,3) and ter(p)&15==8 or s.kind==1 and ter(p)&15==7): continue            # a way out: nobody walks on from there
            for d,(dx,dy) in DIRS.items():
                q=((p[0]+dx)&0x1FFF,p[1]+dy)
                if q in prev or q in P or q in avoid or abs(q[0]-p0[0])>box or abs(q[1]-p0[1])>box: continue
                if q in slide or s.ok(ter(q),ter(p)&0xF,s.level(ter(p)&0xF,fl) if p!=p0 else fl): prev[q]=(p,d); Q.append(q)
        s.seen=prev; return None
    def step(s,d,dash=True,more=False):
        """one place further; more: the next step goes the same way, so the button stays down"""
        a=s.area; p=s.pos; b=(d,"b") if dash else (d,); far=0
        for i in range(60):
            s.run(1,*(b if more or far<3 else ()))
            if s.area!=a: return "area"
            q=s.pos; far=max(abs(q[0]-p[0]),abs(q[1]-p[1]))
            if far>40: return "area"
            if far>=16: return "ok"
            if s.busy() and i>4 and not far: return "busy"
        return "stuck"
    def walk(s,goal,tries=12,dash=True,**k):
        """goal: (x,y), a function, or a list of places"""
        if isinstance(goal,tuple): g0=(goal[0]&0xFFF0,goal[1]&0xFFF0); goal=lambda x,y:(x,y)==g0
        elif isinstance(goal,(list,set)): g1={(x&0xFFF0,y&0xFFF0) for x,y in goal}; goal=lambda x,y:(x,y) in g1
        stuck=0
        for _ in range(tries):
            G={p for p in set(s.gates())|s.pits() if not goal(*p)}; P=None
            for far in ((4,3,2,1) if s.danger else ()):        # as far as may be from those who must not see us
                Z={(x+16*i,y+16*j) for x,y,t,_ in s.people() if t in s.danger for i in range(-far,far+1) for j in range(-far,far+1)}
                P=s.path(goal,**{**k,"avoid":set(k.get("avoid",()))|G|Z})
                if P is not None: break
            if P is None: P=s.path(goal,**{**k,"avoid":set(k.get("avoid",()))|G})
            if P is None and s.blocks():                      # perhaps a gate that opens, or a thing one can move
                P=s.path(goal,**{**k,"avoid":set(k.get("avoid",()))|G,"things":False})
            if P is None: return "no way"
            if not P: s.run(4); return "there"
            for n,d in enumerate(P):
                r=s.step(d,dash,n+1<len(P) and P[n+1]==d)
                if r!="ok": break
                if n%6==5: 
                    pass
            if r=="area" or r=="busy": return r
            if r=="stuck":
                s.run(20); stuck=stuck+1; q=(s.pos[0]&0xFFF0,s.pos[1]&0xFFF0); f=(q[0]+DIRS[d][0],q[1]+DIRS[d][1])
                if f in s.blocks():
                    s.face(d); s.run(4,"a"); s.run(20); s.talk(60)
                    if s.step(d)!="ok" and f in s.blocks(): return "barred"
                elif stuck>5: return "stuck"
        return "tired"
    def map(s,rx=20,ry=14,at=None):
        x0,y0=at or (s.pos[0]&0xFFF0,s.pos[1]&0xFFF0); P={(a,b):t for a,b,t,_ in s.people()}; dr={(x,y) for a,x,y,_,_,_ in DOORS if a==s.area}; print(f"area {s.area:X} kind {s.kind} at {s.pos}")
        for y in range(y0-16*ry,y0+16*ry+1,16): print(f"{y:5} "+''.join("@" if (x,y)==(s.pos[0]&0xFFF0,s.pos[1]&0xFFF0) else "N" if (x,y) in P else "D" if (x,y) in dr else (".#23456789ABCDEF"[t&15] if t<16 else "+") for x in range(x0-16*rx,x0+16*rx+1,16) for t in (s.terrain(x,y),)))
        print("      x from",x0-16*rx,"people",[(a,b,hex(t)) for a,b,t,_ in s.people()])

    def press(s,k,n=5,after=25): s.run(n,k); s.run(after)
    def free(s):
        """can the hero walk? nothing pending and no window for 12 frames"""
        for _ in range(12):
            if s.busy(): return False
            s.run(1)
        return True
    def talk(s,limit=400,keys="a",until=None):
        """presses A until the hero is free again"""
        for i in range(limit):
            n=0
            if s.free() and s.free() and s.free(): return i
            while s.fight and n<4000: s.run(4,"a"); s.run(16); n+=1
            if n>=4000: return "battle without end"
            if until and until(s): return "until"
            if keys=="a" and (s.msg in SHOP or 160<i<210 or i>=210 and i%8>4): s.run(5,"b"); s.run(45); continue
            s.run(4,keys); s.run(10)
        return "endless"
    def face(s,d): s.run(2,d); s.run(14)
    def speak(s,i,limit=400):
        """walks next to person i (his record's number) and talks; over a counter too"""
        for _ in range(6):
            P={n:(x,y) for x,y,t,n in s.people()}
            if i not in P: return "gone"
            x,y=P[i]
            for reach in (16,32):
                N={(x-dx//16*reach,y-dy//16*reach):d for d,(dx,dy) in DIRS.items()}
                r=s.walk(list(N),tries=2)
                if r=="there" or r=="area": break
            if r=="area": return r
            if r!="there": 
                s.run(30); continue
            p=(s.pos[0]&0xFFF0,s.pos[1]&0xFFF0); P={n:(a,b) for a,b,t,n in s.people()}
            if i not in P or P[i]!=(x,y): continue
            
            if p not in N: continue
            s.face(N[p]); m=len(s.log); s.msg=None; s.run(4,"a")
            for _ in range(10):
                s.run(5)
                if s.busy(): return s.talk(limit)
        return "missed"

    flags=property(lambda s:bytes(s.w[0x5480:0x54A0]))
    def newflags(s,old): return [f"{'+' if s.w[0x5480+i]>>b&1 else '-'}{8*i+b:X}" for i in range(32) for b in range(8) if (s.w[0x5480+i]^old[i])>>b&1]      # by bit; the game's own numbers count from the top
    def reach(s,**k): s.path(lambda x,y:False,**k); return s.seen
    land={}
    def pits_of(s,a): return {(x&0xFFF0,y&0xFFF0) for x,y,*_ in SPOTS.get(a,())}
    def pits(s): return {(x&0xFFF0,y&0xFFF0) for x,y,*_ in SPOTS.get(s.area,())}
    def gates(s): return {(x&0xFFF0,y&0xFFF0):(b&0x7FFF,dx,dy) for x,y,dx,dy,b,_ in GATES.get(s.area,[])}
    def ways(s,loose=True):
        """the doors one can get to, and one place of each edge"""
        G=s.gates(); R=s.reach(things=not loose,avoid=s.pits()); q=(s.pos[0]&0xFFF0,s.pos[1]&0xFFF0); L=[p for p in G if p in R and p!=q]+[p for p in G if p==q]; e=[]
        if s.kind in(1,2,3):
            for p in sorted(p for p in R if s.terrain(*p)&15==8 and p not in G):
                if all(abs(p[0]-q[0])+abs(p[1]-q[1])>160 for q in e): e.append(p)
        return L+e
    def look(s,full=True):
        R=s.reach(); P=s.people(); W=s.ways(); n=lambda x,y:any((x+a*k,y+b*k) in R for a,b in DIRS.values() for k in (1,2))
        print(f"== area {s.area:X} kind {s.kind} at {s.pos} party {[w for w in s.party()]} reach {len(R)}"); print("   people",[(i,x,y,f"{t:X}") for x,y,t,i in P if n(x,y)]); G=s.gates(); print("   ways",[f"{x},{y}>{G[x,y][0]:X}" if (x,y) in G else f"{x},{y}>edge" for x,y in W],"shut",[f"{x},{y}>{G[x,y][0]:X}" for x,y in G if (x,y) not in W][:12],"chests",s.chests())
    def party(s): return [s.w[a+0xE] for a in range(0x1000,0x1500,0xA0) if s.w[a] and not s.w[a+0x48]&0x40]
    def settle(s,n=60):
        s.run(n); s.talk()
        for _ in range(20):                                                      # until he stands still, falls and stairs over
            q=(s.area,s.pos); s.run(50); s.talk()
            if q==(s.area,s.pos): break

        while s.w[0x1000]==0: s.run(10)
    def take(s,p):
        """through the doorway p"""
        a=s.area
        if (s.pos[0]&0xFFF0,s.pos[1]&0xFFF0)==tuple(p):                          # stands on it already: off and on again
            for d in DIRS:
                if s.step(d)=="ok": break
            s.run(6)
        r=s.walk(p); q0=(a,)+tuple(p); ok=r=="area"
        if r=="there":
            for _ in range(40):
                if s.area!=a or abs(s.pos[0]-p[0])+abs(s.pos[1]-p[1])>40: ok=True; break
                s.run(5)
        if not ok: return r
        s.settle(110); s.exits[q0]=(s.area,)+s.pos; return "through"
    def go(s,area,goal=None,tries=150):
        """to another area by the table of all doors. A room can fall into parts: which doors one can get to from where one comes in is
        learnt on the way (s.comp); of rooms not seen yet the best is hoped"""
        fresh=False; again=0; K=kin(area); shut=set(); X=tuple(sorted(s.wild)); fl=lambda x,y:(x&0xFFF0,y&0xFFF0)
        if goal is not None and not callable(goal): goal=fl(*goal)
        g2=goal if callable(goal) or goal is None else (lambda x,y:(x,y)==goal)
        for _ in range(tries):
            here=fl(*s.pos); a0=s.area; G=s.gates()
            if a0==0 and s.surveyed!=s.flags: survey(s); s.surveyed=s.flags
            if a0 in K:
                if goal is None: return "there"
                if s.path(g2,avoid={p for p in set(G)|s.pits() if not g2(*p)}) is not None:
                    if goal in G or goal in s.pits(): r=s.take(goal); return "area" if r=="through" else r
                    return s.walk(g2)
                if s.path(g2,avoid={p for p in set(G)|s.pits() if not g2(*p)},things=False) is not None and (a0,"loose") not in shut:
                    r=s.walk(g2)
                    if r in("there","area"): return r
                    shut.add((a0,"loose"))
            W=s.ways(False); H=[p for p in s.reach() if p in s.pits()]; s.comp[(a0,)+here]=[w for w in W if w in G]; s.holes[(a0,)+here]=H; s.closed.add((a0,)+here) if a0 and all(w in G for w in W) else None
            def after(a,w):                                              # where the way w of the area a comes out: (area, place)
                if (a,w) in s.land: return s.land[a,w]
                for x,y,dx,dy,b,_ in GATES.get(a,()):
                    if fl(x,y)==w: return (b&0x7FFF,)+fl(dx,dy)
                for x,y,dx,dy,b in SPOTS.get(a,()):
                    if fl(x,y)==w: return (b&0x1FF,)+fl(dx,dy)
                if w and (a,)+w in s.exits: v=s.exits[(a,)+w]; return (v[0],)+fl(*v[1:])
                if w:                                                    # a place with two sides: the entrance next to this edge
                    L=[(abs(q[2]-w[0])+abs(q[3]-w[1]),q[0],q[1]) for q in GATES[0] if q[4]&0x7FFF==a]
                    if len(L)>1: return (0,)+fl(*min(L)[1:])
                x,y,b=EDGE[a]; return (b&0x7FFF,)+fl(x,y)
            def hit(n):
                a,x,y=n
                if a==0: return area==0 and (goal is None or callable(goal) or island(x+8,y+12,X)==island(goal[0]+8,goal[1]+12,X))
                if a not in K: return False
                c=s.comp.get(n)
                if goal is None or c is None: return True
                return goal in c if fl(*goal) in {fl(q[0],q[1]) for q in GATES[a]} else n!=(a0,)+here and n not in s.bad.get((a,goal),())
            best=None
            for loose,over,fall in ((0,0,0),(0,0,1),(0,1,0),(0,1,1),(1,1,1)):
                Q=collections.deque(); seen={(a0,)+here}
                for w in (s.ways(True) if loose else W)+(H if fall else []):
                    if (loose,a0)+w not in shut: Q.append((after(a0,w),w))
                if a0==0: seen.add(("w",island(*s.pos,X)))
                while Q:
                    n,w=Q.popleft()
                    if hit(n): best=w; break
                    if n in seen: continue
                    seen.add(n); a,x,y=n
                    if a==0:
                        i=island(x+8,y+12,X)
                        if not over or ("w",i) in seen: continue
                        seen.add(("w",i)); Q.extend((after(0,fl(p,q)),w) for p,q in SHORE[X,i]); continue
                    if a not in GATES: continue
                    c=s.comp.get(n); L=[fl(q[0],q[1]) for q in GATES[a]] if c is None else c
                    Q.extend((after(a,p),w) for p in L+(s.holes.get(n,[fl(q[0],q[1]) for q in SPOTS.get(a,())]) if fall else [])); Q.extend((m,w) for m in [after(a,None)]+[(v[0],)+fl(*v[1:]) for k,v in s.exits.items() if k[0]==a and v[0]==0]+[(0,)+fl(q[0],q[1]) for q in GATES[0] if q[4]&0x7FFF==a]) if n not in s.closed else None
                if best: break
            if best is None:
                if fresh: return "no way known"
                fresh=True; s.comp.clear(); s.holes.clear(); s.closed.clear(); s.bad.clear(); shut.clear(); continue      # the story may have opened something
            r=s.take(best)
            if r=="through" and best in s.pits_of(a0): s.land[a0,best]=(s.area,)+fl(*s.pos)
            s.trace and print("     go",hex(a0),here,"by",best,(loose,over,fall),"->",r,hex(s.area),s.pos)
            if a0 in K and goal is not None and not callable(goal): s.bad.setdefault((a0,goal),set()).add((a0,)+here)
            if r!="through":
                if r=="busy" or s.busy(): s.talk(); again=again+1
                else: shut.add((loose,a0)+best)
                if again>4: return "event"
        return "lost"
    def visit(s,talk=True,chest=True,skip=()):
        """talks to everybody one can get to in this room and opens its chests"""
        a=s.area; met=set()
        for c in s.chests() if chest else ():
            b=s.bag; r=s.use(c)
            if s.bag!=b: print(f"      chest {c}: {[v for v in s.bag[0] if v not in b[0]]} {s.bag[1]-b[1]:+}")
            if s.area!=a: return "moved"
        if talk:
            for x,y,t,i in s.people():
                if (i,t) in met or i in skip or t in s.danger or s.path(lambda X,Y:abs(X-x)+abs(Y-y) in(16,32) and (X==x or Y==y)) is None: continue
                met.add((i,t)); f=s.flags; r=s.speak(i)
                if s.flags!=f: print(f"      flags {s.newflags(f)} after person {i} ({t:X}) of area {a:X}")
                if s.area!=a: print(f"      now in area {s.area:X} {s.pos}"); return "moved"
        return "done"
    def explore(s,maxrooms=40,talk=True,stay=None,chest=True):
        """every room of this place (the world map is not entered): talks, opens chests"""
        seen={}; used=set(); n=0; stay=stay or s.area
        while n<maxrooms:
            a=s.area
            if a==0: return "world"
            if (a) not in seen or s.ways()==[]:
                seen[a]=1; r=s.visit(talk,chest)
                if r=="moved": continue
            W=[w for w in s.ways() if (a,)+w not in used and w in s.gates() and w!=(s.pos[0]&0xFFF0,s.pos[1]&0xFFF0)]
            if W:
                w=W[0]; used.add((a,)+w); f=s.flags; r=s.take(w); n+=1
                if r=="busy": s.talk(); r=s.take(w)
                print(f"   {a:X} {w} -> {s.area:X} {s.pos} {r}"+(f" flags {s.newflags(f)}" if f!=s.flags else "")); continue
            L=[(b,(x&0xFFF0,y&0xFFF0)) for b in list(seen)[::-1] for x,y,*_ in GATES[b] if (b,x&0xFFF0,y&0xFFF0) not in used and GATES[b]]
            if not L: return "done"
            b,p=L[0]; used.add((b,)+p); r=s.go(b,p,tries=14); a=s.area
            if r=="area" or a!=b:
                s.settle(100); n+=1; print(f"   {b:X} {p} => {s.area:X} {s.pos} {r}")
                if s.area==0: return "world"
        return "enough"
    def chests(s,kinds=(4,)):
        R=s.reach(); out=set()
        for x,y in list(R):
            for dx,dy in DIRS.values():
                q=(x+dx,y+dy)
                if q not in R and s.terrain(*q)&15 in kinds and s.kind in(2,3): out.add(q)
        return sorted(out)
    def use(s,p,key="a"):
        """walks beside the place p, looks at it and presses A"""
        N={(p[0]-dx,p[1]-dy):d for d,(dx,dy) in DIRS.items()}; r=s.walk(list(N),tries=3); q=(s.pos[0]&0xFFF0,s.pos[1]&0xFFF0)
        if q not in N: return r
        s.face(N[q]); s.run(4,key); s.run(45); return s.talk()
    bag=property(lambda s:([hex(u(s.w,0x5140+2*i)) for i in range(48) if u(s.w,0x5140+2*i)],s.w[0x5020]|s.w[0x5021]<<8|s.w[0x5022]<<16))
# doors of every area, A7:AA00: some things found by place (10 bytes each), then the doors (11 bytes), then where one comes out at the edge
GATES={}; EDGE={}; SPOTS={}
for _a in range(0x1F0):
    _p=ru(F(0xA7,0xAA00)+2*_a)
    if _p<0xADE0: continue
    _o=F(0xA7,_p); _c=D[_o]; SPOTS[_a]=[tuple(ru(_o+1+10*_i+2*_k) for _k in range(5)) for _i in range(_c//10)]; _o+=1+_c; _n=D[_o]; _o+=1
    GATES[_a]=[tuple(ru(_o+11*_i+2*_k) for _k in range(5))+(D[_o+11*_i+10],) for _i in range(_n)]; _o+=11*_n; EDGE[_a]=(ru(_o),ru(_o+2),ru(_o+4))

Game.things=lambda s:[(i,u(s.w,a+0x27)&0xFFF0,u(s.w,a+0x2C)&0xFFF0,s.w[a+0x22],s.w[a+0xF],s.w[a+0x10]) for i,a in ((i,b+0x40*i) for b,n in ((0x1800,10) if s.w[0xF5]==10 else (0x1A00,2),) for i in range(n)) if s.w[a]]
def _blocks(s):
    P=set()
    for i,x,y,t,_,_ in s.things():
        if t==0 or t==2 and (x,y) in SLIDES.get(s.area,()): continue
        P.add((x,y))
        if t in(3,4): P.add((x+16,y))
        if t==3: P|={(x,y-16),(x+16,y-16)}
    return P
Game.blocks=_blocks

def survey(g):
    """while standing on the world map: its terrain, for island(). It changes with the story (bridges, the lake)"""
    global WORLD
    import numpy as np; w=np.frombuffer(bytes(g.w),np.uint8); y,x=np.mgrid[0:512,0:512]*16; b=w[0x8000+((y&0xFF00)>>3)+(x>>8&31)].astype(int); i=(b<<6)+(x>>5&7)+(y>>5&7)*8
    base=g.lg(0x88); f=F(base>>16,base&0xFFFF); d=np.frombuffer(D,np.uint8); t=d[f+i].astype(int); bit=np.array([ru(F(0x81,0xFF48)+2*k) or 0x80>>k for k in range(8)])[i&7]
    for k in range(3): t|=np.where(d[f+u(g.w,0x8E)+(i>>3)+k*u(g.w,0x91)]&bit,0x100<<k,0)
    q=t*4+((x>>4&1)|(y>>4&1)<<1); p=g.lg(0x8B); lo=d[F(p>>16,p&0xFFFF)+q].astype(int); a=w[0x5500+(lo|w[0xC000+q].astype(int)<<8)]
    if WORLD is None or (a!=WORLD).any(): WORLD=a.copy(); PIECES.clear(); SHORE.clear(); np.save(DIR+"/world.npy",a)
PIECES={}

def item(v):
    """name of an entry of the bag: high byte 01.. = count of a thing, 11, 21 ... gear"""
    k=v>>12; o=F(0xA7,(0xF200,0xE200,0xE800,0xE800)[k&3])+(14,16,16,16)[k&3]*(v&255); n=v>>8&15
    return "".join(chr(c-32) if 0x81<=c<=0x9A else chr(c-128) if 0xC1<=c<=0xDA else "." if c==0x3C else chr(c) if 0x30<=c<0x3A else "~" if c else "" for c in D[o:o+8]).strip()+(f"x{n}" if n>1 else "")+f"[{v&255:X}]"
Game.names=lambda s:[item(u(s.w,0x5140+2*i)) for i in range(96) if u(s.w,0x5140+2*i)>>8]

def until_phase(s,want):
    """on the world map, back and forth till the time of day ($5023) is one of these: 6, 7 = night, 2, 3 = day"""
    n=0; G=s.gates(); s.walk(lambda x,y:min(abs(x-a)+abs(y-b) for a,b in G)>=64)
    while s.w[0x5023] not in want and n<6000:
        for d in ("down","up","left","right"):
            r=s.step(d)
            if r=="ok": s.step({"down":"up","up":"down","left":"right","right":"left"}[d]); n+=2; break
        else: return "stuck"
        if s.area: return "off the map"
    return n
Game.until_phase=until_phase

def lead(s,who):
    """puts this hero in front: the menu's sixth icon"""
    for _ in range(3):
        P=s.party()
        if P[0]!=who:
            if who not in P: return False
            for k in ["select",0,"a"]+["right"]*5+["a","a"]+["down"]*(P.index(who)-1)+["a","b","b",0,"b","b",0]: s.run(90) if k==0 else (s.run(5,k),s.run(40))
            s.talk(5)
        s.wild=(4,) if s.party()[0]==1 else ()
        if s.party()[0]==who: return True
    return False
Game.lead=lead

def use_item(s,num,who=0,see=None):
    """uses a thing of the bag (its number, as in names()) through the menu"""
    L=[u(s.w,0x5140+2*i) for i in range(128)]; I=[i for i,v in enumerate(L) if v>>8 and v>>8<16 and v&255==num]
    if not I: return "not in the bag"
    i=I[0]; n=len(s.log); K=["select",0,"a","a",0,"a"]+["down"]*(i//3)+["right"]*(i%3)+["a",0]
    for k in K: s.run(90) if k==0 else (s.run(5,k),s.run(30))
    if see: s.shot(see)
    for k in ["down"]*who+["a",0]: s.run(90) if k==0 else (s.run(5,k),s.run(30))
    for _ in range(12):
        if s.free() and s.free(): break
        s.run(5,"b"); s.run(60)
    s.talk(); return s.log[n:]
Game.use_item=use_item

# panels that carry the party off (areas B5-B8): positions 8A:FBEC, direction and where it ends 8A:FB0E
SLIDES={}
for _a,_x,_y in ((0xB5,0,0),(0xB6,0xA,6),(0xB7,0x2C,0x1E),(0xB8,0x4E,0x36)):
    _o=F(0x8A,0xFBEC)+_x; _i=0
    while ru(_o)<0x8000:
        _p=(ru(_o),ru(_o+2)); _d=D[F(0x8A,0xFB0E)+_y+3*_i]; _v=ru(F(0x8A,0xFB0F)+_y+3*_i)
        _q=(_p[0],_v-12) if _d==0 else (_p[0],_v+20) if _d==16 else (_v+16,_p[1]) if _d==8 else (_v-16,_p[1])
        SPOTS[_a].append(_p+_q+(_a,)); SLIDES.setdefault(_a,set()).add((_p[0]&0xFFF0,_p[1]&0xFFF0)); _o+=4; _i+=1

# doors that are story code, not in the table: (area, x, y) -> (area, x, y)
for _a,_x,_y,_b,_p,_q in ((0xB4,7544,23804,0xB2,3704,29004),(0xB2,3704,29004,0xB4,7544,23788),(0,4152,1164,0xB1,6024,22252),(0xC2,1704,26172,0xC1,1336,27004),(0xC1,1336,27004,0xC2,1704,26172)): GATES[_a].append((_x,_y,_p,_q,_b,0))

# the giant's heart (flag 49): spots that carry the party about, 85:B5C3-B768
for _a,_x,_y,_b,_p,_q in ((0xAD,0x1B28,0x515C,0xAC,0x1E98,0x521C),(0xAD,0x1AE8,0x515C,0xAD,0x1AF8,0x51FC),(0xAD,0x1A68,0x521C,0xAD,0x1B28,0x515C),(0xAD,0x1A48,0x51BC,0xAD,0x1AE8,0x515C),
  (0xAD,0x1A88,0x515C,0xAC,0x1D68,0x521C),(0xAD,0x1B98,0x521C,0xAC,0x1D68,0x521C),(0xAC,0x1E98,0x521C,0xAD,0x1AF8,0x51FC),(0xAC,0x1E98,0x51DC,0xAD,0x1AF8,0x51FC),(0xAC,0x1D68,0x521C,0xAD,0x1AF8,0x51FC),
  (0xAC,0x1DA8,0x51BC,0xAD,0x1B98,0x521C),(0xAC,0x1E48,0x51FC,0xAC,0x1E08,0x51BC),(0xAC,0x1E38,0x515C,0xAD,0x1A68,0x521C),(0xAC,0x1E08,0x51BC,0xAC,0x1E48,0x51FC),(0xAC,0x1E08,0x515C,0xAB,0x1988,0x56BC),(0xAB,0x1988,0x56BC,0xAD,0x1AF8,0x51FC)):
    SPOTS[_a].append((_x,_y,_p,_q,_b))
for _x in (5192,5208,5224,5240): SPOTS[0xA9].append((_x,21500,_x,21836,0xA9))      # the lake shrine's current
for _x in (4680,4696,4712,4728): SPOTS[0xA9].append((_x,21500,_x,21836,0xA9))
SPOTS[0xA9].append((5192,21900,2440,23436,0xA1))

def marks(s):
    """the whole room: + = one can get there, letters = kinds of ground"""
    R=s.reach(); xs=[x for x,y in R]; ys=[y for x,y in R]
    for y in range(min(ys)-64,max(ys)+65,16): print(y,"".join("@" if (x,y)==(s.pos[0]&0xFFF0,s.pos[1]&0xFFF0) else "+" if (x,y) in R else ("." if s.terrain(x,y)==0 else "#" if s.terrain(x,y)&15 in(1,2,3) else f"{s.terrain(x,y)&15:X}") for x in range(min(xs)-64,max(xs)+200,16)))
    print("x from",min(xs)-64,s.things(),s.people())
Game.marks=marks
