#!/bin/bash
# tdis.sh <from> <to> ...: compact GBA disassembly of Breath of Fire (I), literals as values
while [ $# -gt 1 ]; do echo "## $1"; bash tools/survey/thumb.sh "roms/bof1/gba/Breath of Fire (USA).gba" $1 $2 | cut -d" " -f2- | cut -c1-52 | sed "s/ @ 0x[0-9a-f]*//; s/^80//; s/0x80\([0-9a-f]\{5\}\)$/\1/; s/adds \(r[0-9]*\), \(r[0-9]*\), #0$/mov \1,\2/; s/lsls/lsl/; s/lsrs/lsr/; s/movs/mov/; s/adds/add/; s/subs/sub/; s/\.n / /; s/, /,/g" | paste -sd"|"; shift 2; done
