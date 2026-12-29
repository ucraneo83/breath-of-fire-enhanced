#!/bin/bash
# Breath of Fire - Enhanced: clean ROM, enlarged to 2 MB, + the rewritten text (the user's own patch file) + src/bof1/main.asm -> build/bof1.sfc
cd "$(dirname "$0")/.." && R=""; for r in 17 18 19; do R="$R,$(printf "%X" $((0x5000+r*32+5))):22"; done
C="roms/bof1/snes/Breath of Fire (USA).sfc"
python3 -I tools/fan_base_bof1.py "$C" base/fan/bof1/BoFI_WotG_106.ips build/base_bof1.sfc >build/base_bof1.log || { tail -1 build/base_bof1.log; exit 1; }
python3 -I tools/gifts_bof1.py "roms/bof1/gba/Breath of Fire (USA).gba" build/gifts_bof1.asm && python3 -I tools/save_icon_bof1.py && python3 -I tools/ribbon_data.py 1 src/ribbon_letters.txt build/ribbon_bof1.asm 0x220 1 0 "${R#,}" || exit 1
cp build/base_bof1.sfc build/bof1.sfc && "${ASAR:-asar}" src/bof1/main.asm build/bof1.sfc && python3 -I tools/overlap.py src/bof1/main.asm build/base_bof1.sfc build/bof1.sfc && echo "built build/bof1.sfc"
