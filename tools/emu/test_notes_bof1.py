"""His Note and Her Note can be read in the menu. usage: test_notes_bof1.py <patched rom> <out dir>
Bag: His Note, Her Note, Marble, Herb; each is chosen under USE. The window with the text must open and close again; the notes stay."""
import sys,os
os.environ.setdefault("FF4_SAVE_FILL","0xFF"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import retro
from PIL import Image
rom,out=sys.argv[1:3]; r=retro.Retro(retro.CORES[".sfc"],rom,out); r.skip_film=False; r.flat=False; r.run(2); r.load_state(f"{out}/field1.state"); r.run(5)
bag=bytes([103,1,104,1,18,1,8,1])+bytes(56); r.poke(0x5140,bag)
def key(k,n=40): r.press(k,5); r.run(n)
def pic(n): r.frame_png(f"{out}/{n}.png"); return Image.open(f"{out}/{n}.png").convert("RGB")
key("select",150); key("a",60); key("a",60); key("a",60); base=pic("notes_list"); bad=[]; P=[base]
for i,n in enumerate(("his","her","marble","herb")):
    st=f"{out}/notes.state"; r.save_state(st)
    for k in ("","right","right right","down")[i].split(): key(k,25)
    here=pic("n0"); key("a",300); a=pic(f"notes_{n}"); src=r.wram()[0xF44]; key("a",90); b=pic("n1"); P+=[a,b]
    if i<2:
        ok=a.tobytes()!=here.tobytes() and b.tobytes()==here.tobytes() and r.wram()[0x5140:0x5148]==bag[:8] and src==0xB7; print(n,"window",a.tobytes()!=here.tobytes(),"back",b.tobytes()==here.tobytes(),"text bank",hex(src),"bag same",r.wram()[0x5140:0x5148]==bag[:8]); ok or bad.append(n)
    else: print(n,"text bank",hex(src)); src==0xB7 and bad.append(n)
    r.load_state(st); r.run(2)
W=Image.new("RGB",(256*len(P),224)); [W.paste(p,(256*i,0)) for i,p in enumerate(P)]; W.save(f"{out}/notes.png"); print("NOTES","PASS" if not bad else "FAIL "+str(bad))
