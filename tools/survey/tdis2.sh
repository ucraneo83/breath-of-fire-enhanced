#!/bin/bash
# tdis2.sh <from> <to> ...: compact GBA disassembly of Breath of Fire II, literals as values
while [ $# -gt 1 ]; do echo "## $1"; bash tools/survey/thumb.sh "roms/bof2/gba/Breath of Fire II (USA).gba" $1 $2 | sed 's/^ *80//; s/\t/ /g; s/  */ /g; s/ @ 0x[0-9a-f]*//; s/#\([0-9]*\) *$/#\1/; s/\.n / /; s/, /,/g; s/ $//' | cut -c1-52 | paste -sd"|"; shift 2; done
