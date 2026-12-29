#!/bin/bash
# thumb.sh <gba rom> <from> <to>: disassembly with the literals it loads shown as values
arm-none-eabi-objdump -D -b binary -m arm7tdmi -M force-thumb --adjust-vma=0x08000000 --start-address=$2 --stop-address=$3 "$1" | tail -n +8 | cut -f1,3- | python3 -I -c "
import sys,re,struct
g=open(sys.argv[1],\"rb\").read()
for l in sys.stdin:
    m=re.search(r\"\(0x(8[0-9a-f]+)\)\",l)
    if m and \"ldr\" in l and \"[pc\" in l: l=re.sub(r\"\[pc.*\",\"=0x%08x\"%struct.unpack_from(\"<I\",g,int(m.group(1),16)-0x08000000)[0],l.rstrip())+\"\n\"
    print(l.rstrip().replace(\"\t\",\" \"))
" "$1"
