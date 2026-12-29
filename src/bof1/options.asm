; Breath of Fire - Enhanced: the GBA version's option "Dash  Norm / Auto" in the SNES option screen. New code.
; Auto = always dash, B walks (GBA 0x0802C45C). Kept in bit 7 of the Stereo / Mono byte $7E500B: saved with the
; other options, 0 in every old save file. The row is the empty line between "Cancel" and "Y key".
; The screen is a list of states (tables $87:BD74 and $87:BD9A, state in $03); ours is $0C. Bank $87 is full: the
; code is here and calls the game's own small routines with Call87.

!OPT = $7E500B
!DASHROW = $0420                ; cursor cell of the first word; the second is 12 bytes on

macro call87(address)           ; a routine that ends with RTS: returns over the RTL at $87:BD99
    phk
    pea.w ?back-1
    pea.w $BD98
    jml $870000|<address>
?back:
endmacro

assert read4($87BD69) == $A5EB00A9 && read4($87BD8A) == $A5EB00A9 && read1($87BD99) == $6B, "option states differ"
assert read4($87BDAB) == $80BD8022 && read2($87BDAF) == $0024, "option text differs"
assert read4($87BF1A) == $A0A20E64 && read4($87BFA6) == $0E8501A9, "option rows differ"
assert read4($87BE28) == $7E500BAF && read4($87BE95) == $7E500B8F && read4($87C132) == $7E500BAF && read4($94E9E7) == $7E500BAF, "sound option differs"
assert read4($87C122) == $7E500AAF, "option colours differ"

org $87BD69 : jsl States : beq + : rts
+   jmp ($BD74,x) : nop
org $87BD8A : jsl States : bne +
    jsr ($BD9A,x)
+
org $87BDAB : jsl Texts                 ; the two bytes after it stay: the text's number
org $87BF1A : jsl DashEnter : clc : rts ; down from Cancel
org $87BFA6 : jsl DashEnter : clc : rts ; up from Y key
org $87C122 : jsl Colours
org $87BE28 : jsl SoundLoad
org $87C132 : jsl SoundLoad
org $94E9E7 : jsl SoundLoad
org $87BE95 : jsl SoundStore

org $B7A000
SoundLoad:
    lda.l !OPT : and.b #$7F
    rtl
SoundStore:                     ; keeps the dash bit
    pha
    lda.l !OPT : and.b #$80 : ora $01,s : sta.l !OPT
    pla
    rtl

Colours:                        ; the row's words with the others
    jsl DashColour
    lda.l $7E500A
    rtl

DashColour:                     ; the chosen word white, the other grey (as $87:C14C)
    php : sep #$20 : rep #$10 : phx : phy
    lda.l !OPT : and.b #$80 : beq .n
    lda.b #$1C
.n
    ldx.w #!DASHROW+2 : jsr .word
    lda.l !OPT : and.b #$80 : eor.b #$80 : beq .a
    lda.b #$1C
.a
    ldx.w #!DASHROW+14 : jsr .word
    ply : plx : plp
    rtl
.word
    pha : ldy.w #4
.cell
    lda.l $7E2001,x : and.b #$E3 : ora $01,s : sta.l $7E2001,x
    lda.l $7E2041,x : and.b #$E3 : ora $01,s : sta.l $7E2041,x
    inx #2 : dey : bne .cell
    pla
    rts

Texts:                          ; the game's text $24, then our line
    jsl $80BD80 : dw $0024
    jsl .own
    rep #$20
    lda $01,s : inc #2 : sta $01,s      ; over the text number
    sep #$20
    rtl
.own                            ; as $80:BD80, with the text's address instead of its number
    php : phd
    rep #$30
    lda.w #DashText : sta.w $0010
    sep #$20
    lda.b #bank(DashText) : sta.w $0012
    rep #$20
    ldx.w #$0024 : txy
    jml $80BDD7

DashText:                       ; letters: a = $81, A = $C1, $7F = space
    db $20 : dw $0414
    db $C4,$81,$93,$88,$7F,$7F,$7F,$CE,$8F,$92,$8D,$7F,$7F,$C1,$95,$94,$8F,$00

DashEnter:                      ; D = $0F00; cursor on the word that is chosen
    lda.l !OPT : asl : lda.b #$00 : rol : sta $04
    stz $0E
    ldx.w #!DASHROW : lda.b #$0C
    %call87($C276)
    lda.b #$0C : sta $03
    rtl

States:                         ; Z = 1: a state of the game, X = its number; Z = 0: ours, done (carry as the game's)
    lda $03 : and.b #$7F : cmp.b #$0C : beq .dash
    lda.b #$00 : xba : lda $03 : and.b #$7F : tax
    sep #$02
    rtl
.dash
    lda.b #$01 : sta.w $000A
    %call87($D260)              ; left, right
    %call87($D15B)              ; the button that closes the menu
    bcc .open
    %call87($BE42)
    rep #$02 : rtl
.open
    %call87($D1CB)              ; back
    bcc .in
    %call87($BE49)
    rep #$02 : rtl
.in
    %call87($D244)              ; up, down
    beq .same
    bpl .down
    %call87($D2E2)
    lda.b #$01 : jsl $94EA24
    lda.b #$01 : sta $0E
    stz $04
    ldx.w #$03A0 : lda.b #$00
    %call87($C276)
    lda.b #$06 : sta $03
    clc : rep #$02 : rtl
.down
    %call87($D2E2)
    lda.b #$01 : jsl $94EA24
    stz $0E : stz $04
    ldx.w #$04A0 : lda.b #$00
    %call87($C276)
    lda.b #$08 : sta $03
    clc : rep #$02 : rtl
.same
    %call87($D1B1)              ; choose
    bcc .done
    lda.b #$02 : jsl $94EA24
    lda.l !OPT : and.b #$7F
    pha
    lda $04 : beq .put
    pla : ora.b #$80 : pha
.put
    pla : sta.l !OPT
    jsl DashColour
    lda.b #$01 : sta.w $00A5    ; show it
.done
    clc : rep #$02 : rtl
assert pc() <= $B7B000
