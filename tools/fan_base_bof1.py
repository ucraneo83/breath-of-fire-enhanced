#!/usr/bin/env python3
"""fan_base_bof1.py <clean rom> <BoFI_WotG_106.ips> <out rom>: the ROM our Breath of Fire patch is built on: the user's clean ROM with
the script of "Breath of Fire: War of the Goddess" 1.06 by FlamePurge (script expansion, tools and tiles: Justin3009; font: Ryusui).
Both files are the user's own; nothing of them is kept in our files. Only what belongs to the text is taken. Every place the patch
changes must be in one of the two lists, or this stops: docs/SCRIPT-bof1.md."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from apply_ips import apply
from hashlib import sha1
TAKE=[ # bank, from, to (included), what
 (0x80,0xB4F3,0xB5E6,"messages: 3-byte addresses at B0:8000"),(0x80,0xBBE1,0xBC06,"messages, second place"),
 (0x80,0xE0B7,0xE0B7,"names of spells from 8D:9800"),(0x80,0xE11B,0xE11B,"names of spells from 8D:9800"),
 (0x81,0x8A71,0x90D5,"signs of the menus: their new places in the font"),(0x81,0x9608,0x984B,"names of the heroes"),(0x81,0xFB84,0xFDDD,"words of the menus"),
 (0x83,0xD5A9,0xD5C1,"messages after a battle"),
 (0x87,0xCACC,0xCD59,"message numbers without their unused top bit"),(0x87,0xD023,0xD052,"font"),(0x94,0xEF8E,0xEFBD,"font"),
 (0x8B,0x80C0,0x8BFF,"words of the menus, name entry, opening scroll"),(0x8B,0x9000,0x9FFF,"names of spells"),(0x8B,0xA000,0xAF7F,"names of monsters"),(0x8B,0xB700,0xB8FF,"words of the battle"),
 (0x8C,0x8000,0xFFFF,"font routines; the old messages are gone"),(0x8D,0x8000,0xFFFF,"names of spells; the old messages are gone"),(0x8E,0x8000,0xFFFF,"font"),
 (0xA4,0xCA41,0xE69E,"letters of the messages, signs for the kinds of gear"),(0x95,0xC600,0xCB5F,"small signs of the font"),(0xA7,0xE200,0xFCFF,"names of weapons, armour, things and places"),
 (0xB0,0x8000,0xFFFF,"messages"),(0xB1,0x8000,0xFFFF,"messages"),(0xB2,0x8000,0xFFFF,"messages"),(0xB3,0x8000,0xFFFF,"messages"),(0xB4,0x8000,0xFFFF,"messages")]
LEAVE=[
 (0x80,0xFFDC,0xFFDF,"checksum"),(0x81,0xEFF6,0xF440,"Shin and Debo swapped"),(0x83,0x8A4E,0x8A66,"Shin and Debo swapped"),(0x83,0x9E92,0x9E92,"Shin and Debo swapped"),
 (0x83,0xA44B,0xA44B,"Shin and Debo swapped"),(0x84,0xFF7A,0xFF7A,"Shin and Debo swapped"),(0x87,0x8C39,0x8C39,"Shin and Debo swapped"),(0x87,0xA631,0xA631,"Shin and Debo swapped"),
 (0x87,0x97AC,0x97AF,"its dash (we have the GBA's)"),(0x87,0x9FE4,0x9FE7,"its dash"),(0x87,0xB009,0xB00C,"its dash"),
 (0x87,0xCA7A,0xCA7A,"Shin and Debo swapped"),(0x87,0xCE9D,0xCEA2,"Shin and Debo swapped"),(0x8A,0xE263,0xFD8C,"Shin and Debo swapped"),
 (0x8B,0xCC1F,0xCC21,"Shin and Debo swapped"),(0x8B,0xD5AF,0xD623,"credits on the first screen"),(0x8F,0xC0A0,0xC0BB,"colours at the start"),(0x8F,0xC4A2,0xC4BF,"order of the places one can warp to"),(0x8F,0xEB2E,0xEB2E,"Shin and Debo swapped"),
 (0xA4,0xE900,0xE93E,"first screen"),(0xA5,0xD46C,0xD4D5,"figures in a town"),(0xA6,0xB96C,0xC0D7,"figures in a town")]
ELEMENT={0x91BF,0x9236,0x927A,0x9313,0x9467,0x94BC,0x94CD,0x9500,0x9522,0x9533}      # bank 8B: elements of spells ("Elemental Resurgence"), a change of the balance: left
f=lambda b,a:(b&0x7F)<<15|a&0x7FFF
def base(clean,ips):
    A=bytes(clean); assert sha1(A).hexdigest()=="b8a9e3023b92e0f4139428f6d7a9e0f9db70f60e","not the clean USA ROM"
    assert sha1(ips).hexdigest()=="68ef9450a0cbad9f9b46b6ca016142c38b47f647","not War of the Goddess 1.06"
    B,_=apply(A,ips); A+=bytes(len(B)-len(A)); R=bytearray(A); own={}; n={}
    for t,L in (("take",TAKE),("leave",LEAVE)):
        for b,x,y,w in L:
            for i in range(f(b,x),f(b,y)+1): assert i not in own or own[i][0]==t,(hex(b),hex(x)); own[i]=(t,w)
    for i in range(len(A)):
        if A[i]==B[i] or i>=0x1A8000: continue                        # B5-BF: filler
        assert i in own,"change not listed: %02X:%04X"%(0x80|i>>15,0x8000|i&0x7FFF)
        t,w=own[i]
        if i>>15==0x0B and (0x8000|i&0x7FFF) in ELEMENT: t,w="leave","elements of spells"
        n[t,w]=n.get((t,w),0)+1
        if t=="take": R[i]=B[i]
    s,d=f(0x8B,0x97BD),f(0x8B,0x97CC); assert bytes(B[s:s+4])==b"\xC4\x85\x82\x8F" and A[s:s+4]==b"\xD3\x88\x89\x8E"      # Shin and Debo stay where they are
    R[s:s+8],R[d:d+8]=R[d:d+8],R[s:s+8]
    o=f(0xB0,0xF789); e=o+0x60                                          # message 343: a "that" too many at the end of its first line
    assert bytes(R[o+18:o+24])==bytes.fromhex("7F03DC0203DC") and R[e-1]==1 and R[f(0xB0,0x8000)+3*343:f(0xB0,0x8000)+3*343+3]==bytes.fromhex("89F7B0")
    R[o+18:e]=R[o+21:e]+bytes([1,1,1])                                  # three bytes less; the next message stays in its place
    R[0x1A8000:]=bytes(len(R)-0x1A8000)                                 # B5-BF: for our own code
    # two more slips (the user's wish, 2026-12-30). A message begins where its three bytes in the list B0:8000 say and ends with 01
    def message(n): p=f(0xB0,0x8000)+3*n; o=f(R[p+2],R[p]|R[p+1]<<8); return p,o,bytes(R[o:R.index(1,o)+1])
    p,o,m=message(1280); assert m[:12]==bytes.fromhex("036A7F03F77F0911257F03F7")       # an article too many before the city's name
    R[o:o+len(m)]=m[:3]+m[6:]+bytes([1,1,1])
    p,o,m=message(1368); assert len(m)==144 and m.count(bytes.fromhex("81937F036F257F"))==1  # an article too few: two bytes more, so it moves to B5:8000
    m=m.replace(bytes.fromhex("81937F036F257F"),bytes.fromhex("81937F817F036F257F"))
    R[0x1A8000:0x1A8000+len(m)]=m; R[p:p+3]=bytes([0x00,0x80,0xB5])
    return R,n,B
if __name__=="__main__":
    R,n,B=base(open(sys.argv[1],"rb").read(),open(sys.argv[2],"rb").read()); open(sys.argv[3],"wb").write(R)
    for t in ("take","leave"): print(t+":","; ".join(f"{w} {k}" for (x,w),k in n.items() if x==t))
