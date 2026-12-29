#!/bin/bash
# Breath of Fire II - Enhanced: clean ROM + the retranslation (the user's own patch file) + src/bof2/main.asm -> build/bof2.sfc
cd "$(dirname "$0")/.." && R=""; for r in 24 25 26 27; do R="$R,$(printf "%X" $((0x4C00+r*32+21))):11,$(printf "%X" $((0x5000+r*32))):11"; done
[ -f build/faces_bof2.bin ] && [ build/faces_bof2.bin -nt tools/faces_data_bof2.py ] || python3 -I tools/faces_data_bof2.py "roms/bof2/gba/Breath of Fire II (USA).gba" build/faces_bof2.bin || exit 1
C="roms/bof2/snes/Breath of Fire II (USA).sfc"; G="roms/bof2/gba/Breath of Fire II (USA).gba"
python3 -I tools/fan_base_bof2.py "$C" "base/fan/bof2/Breath of Fire 2 Retranslation (v1.2b).ips" "$G" build/base_bof2.sfc build/fan_text_bof2.asm || exit 1
python3 -I tools/ribbon_sprites.py src/ribbon_letters.txt build/ribbon_bof2.asm 40 118 0xE0 && cp build/base_bof2.sfc build/bof2.sfc && "${ASAR:-asar}" src/bof2/main.asm build/bof2.sfc && python3 -I tools/overlap.py src/bof2/main.asm build/base_bof2.sfc build/bof2.sfc && echo "built build/bof2.sfc"
