#!/usr/bin/env python3
"""apply_ips.py <clean rom> <patch.ips> <out rom>: applies an IPS patch. The patches of the fan translations are the user's own downloads."""
import sys
def apply(rom,p):
    assert p[:5]==b"PATCH"; b=bytearray(rom); o=5; runs=[]
    while p[o:o+3]!=b"EOF":
        a=int.from_bytes(p[o:o+3],"big"); n=int.from_bytes(p[o+3:o+5],"big"); o+=5
        if n: d=p[o:o+n]; o+=n
        else: d=p[o+2:o+3]*int.from_bytes(p[o:o+2],"big"); o+=3
        if len(b)<a+len(d): b+=bytes(a+len(d)-len(b))
        b[a:a+len(d)]=d; runs.append((a,len(d)))
    cut=int.from_bytes(p[o+3:o+6],"big") if len(p)>=o+6 else 0
    return (b[:cut] if cut else b),runs
if __name__=="__main__":
    b,r=apply(open(sys.argv[1],"rb").read(),open(sys.argv[2],"rb").read()); open(sys.argv[3],"wb").write(b); print(sys.argv[3],"bytes",hex(len(b)),"records",len(r))
