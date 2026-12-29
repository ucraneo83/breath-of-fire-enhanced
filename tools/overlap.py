#!/usr/bin/env python3
"""overlap.py <main.asm> <clean rom> <built rom>: do two of our source files write to the same place? asar does not notice it:
its read4() sees the clean ROM, so an assert that a place is empty cannot see our own code there. Every included file is
assembled alone on a clean copy; the changed places of two files must not meet, and together they must make the built ROM."""
import sys,os,re,subprocess
main,clean,built=sys.argv[1:4]; d=os.path.dirname(main); C=open(clean,"rb").read(); B=open(built,"rb").read()
src=open(main).read(); files=re.findall(r'^\s*incsrc\s+"([^"]+)"',src,re.M); head=re.sub(r'^\s*incsrc.*$',"",src,flags=re.M); own={}; bad=0; skipped=[]
if any(re.search(r"^\s*hirom\b",open(os.path.join(d,f)).read(),re.M) for f in files): head+="\nhirom\n"      # said once, in the first file that needs it
for f in files:
    t=os.path.join(d,"_one.asm"); rom="build/_one.sfc"; open(t,"w").write(head+f'\nincsrc "{f}"\n'); open(rom,"wb").write(C)
    r=subprocess.run([os.environ.get("ASAR","asar"),"--fix-checksum=off",t,rom],capture_output=True,text=True)
    if r.returncode: skipped.append((f,next((l for l in (r.stdout+r.stderr).splitlines() if "error" in l),"?")[:120])); continue
    R=open(rom,"rb").read(); K=C+bytes(len(R)-len(C)); step=4096
    for a in range(0,len(R),step):
        if R[a:a+step]!=K[a:a+step]:
            for i in range(a,min(a+step,len(R))):
                if R[i]!=K[i]:
                    if i in own: bad+=1; bad<=8 and print(f"OVERLAP at file place {i:06X}: {own[i][0]} and {f}")
                    own[i]=(f,R[i])
for x in (os.path.join(d,"_one.asm"),"build/_one.sfc"):
    if os.path.exists(x): os.remove(x)
wrong=[i for i,(f,v) in own.items() if B[i]!=v]
print("files",len(files),"not assembled alone",skipped,"| bytes",len(own),"| in two files",bad,"| not in the built ROM",len(wrong)); print("OVERLAP","PASS" if not bad and not wrong and not skipped else "FAIL"); sys.exit(bool(bad or wrong or skipped))
