"""replay_bof1.py <movie.json[.gz]> [save <name>]: plays a recorded run from power-on on build/bof1.sfc and says where it ended.
save: keeps the end as a state for play_bof1.py (build/play/<name>.state)"""
import sys,os,json,gzip,time,zlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from play_bof1 import *
f=sys.argv[1]; M=json.load(gzip.open(f) if f.endswith("gz") else open(f)); r=Fast(retro.CORES['.sfc'],ROM,DIR); r.skip_film=False; r.flat=False; t=time.time()
for m in M:
    if m[0]=="poke": r.poke(m[1],bytes.fromhex(m[2])); continue
    r.held={retro.BUTTONS[x] for x in m[0].split("+") if x}
    for _ in range(m[1]): r.run(1)
w=r.wram(); print("frames",r.count,"= %.0f min of play"%(r.count/60.1/60),"in %.0f s"%(time.time()-t),"area",hex(u(w,0xC8E)),"at",(u(w,0x1006),u(w,0x1009)),"story flags",bytes(w[0x5480:0x54A0]).hex(),"CRC of work RAM %08X"%zlib.crc32(w[:0x1F000]))
if sys.argv[2:3]==["save"]: r.save_state(f"{DIR}/{sys.argv[3]}.state"); json.dump(M,open(f"{DIR}/{sys.argv[3]}.json","w")); print("kept as",sys.argv[3])
