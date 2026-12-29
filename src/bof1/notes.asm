; Breath of Fire - Enhanced: His Note and Her Note (things 103, 104) can be read in the menu, as on the Game Boy Advance
; (0x0806B224, 0x0806B29C: a window with one message, then a button). The SNES game has the same steps for "this cannot
; be used here" at $87:BAF4; the two notes use them and only the text is another one. The wording is ours.

assert read2($87B954+2*103) == $BA80 && read2($87B954+2*104) == $BA80, "handlers of the things differ"
assert read4($87BAF4) == $0C2024A9 && read4($87BAF8) == $0705A2DD && read4($87BAFC) == $80B4E222, "line in the menu differs"
assert read1($A7F200+14*103+8) == $F0 && read1($A7F200+14*104+8) == $F0, "records of the notes differ"

org $87B954+2*103 : dw $BAF4, $BAF4     ; was $BA80: nothing happens
org $87BAFC : jsl NoteText              ; was JSL $80B4E2
org $A7F200+14*103+8 : db $D0           ; can be chosen under USE
org $A7F200+14*104+8 : db $D0

org $B7D800
NoteText:                               ; X = number of the usual line; $14 = the thing
    jsl $80B4E2
    lda $14 : and.b #$7F
    cmp.b #103 : beq .his
    cmp.b #104 : bne .done
    ldx.w #TxtHerNote : bra .set
.his
    ldx.w #TxtHisNote
.set
    stx.w $0F42
    lda.b #bank(TxtHisNote) : sta.w $0F44
.done
    rtl

cleartable
'a' = $81
'b' = $82
'c' = $83
'd' = $84
'e' = $85
'f' = $86
'g' = $87
'h' = $88
'i' = $89
'j' = $8A
'k' = $8B
'l' = $8C
'm' = $8D
'n' = $8E
'o' = $8F
'p' = $90
'q' = $91
'r' = $92
's' = $93
't' = $94
'u' = $95
'v' = $96
'w' = $97
'x' = $98
'y' = $99
'z' = $9A
'I' = $C9
'L' = $CC
' ' = $7F
'.' = $3C
',' = $25
'!' = $3E
':' = $27
'^' = $29                               ; '
'/' = $02                               ; next line
TxtHisNote: db "It reads:/It^s not a weapon. It^s/a tool for digging.", $01
TxtHerNote: db "It reads:/Let^s be friends!", $01
cleartable
