; Breath of Fire II - Enhanced: the GBA version's option "Dash  Nrml / Auto" in the SNES option screen. New code.
; Auto = always dash, B walks (GBA 0x0801228A). Kept in bit 7 of the Stereo / Mono byte $7E500B: saved with the
; other options, 0 in every old save file.
; The screen is a list of states. The retranslation has a list of its own (C0:FE2C) with a row for the message window (state $0A);
; its states $0E to $14 do nothing. $0E is ours. Rows now: speed, sound, music, message window, dash, Done.

!OPT = $7E500B
!NRML = $0518                   ; cells of the two words in the screen buffer $7E2000
!AUTO = $052A

assert read2($C0985E) == $BDAA && read2($C0FE3A) == $FE44 && read4($C0FEC8) == $60FEA520, "option text or states differ"
assert read4($C0FE80) == $5E8D00A9 && read4($C0270B) == $EF3801A9, "option rows differ"
assert read4($C02699) == $2033A820 && read2($C0FE36) == $FE45, "the old row's code is not free"
assert read4($C025AD) == $7E500BEF && read4($C02660) == $7E500BEF && read4($C02C44) == $7E500BEF, "sound option differs"
assert read4($C025ED) == $7E500B8F && read4($C03CEB) == $7E500BAF && read4($C04625) == $7E500BAF && read4($C04663) == $7E500BAF, "sound option differs"

org $C0985E : dw $C600                  ; build/fan_text_bof2.asm (tools/fan_base_bof2.py)
org $C0FE80 : jsl DashEnter : rts       ; down from the message window
org $C0270B : jsl DashEnter : rts       ; up from Done
org $C0FE3A : dw DashState
org $C0FEC8 : jmp DashFirst
org $C02699                             ; the code of the original's row in this place, 100 bytes; nothing leads here any more
DashState: jsr $33A8 : jsl DashRow : rts
DashFirst: jsr $FEA5 : jsl DashColour : rts
org $C025AD : jsl SoundOther            ; A = 1, carry set: was SBC !OPT
org $C02660 : jsl SoundOther
org $C02C44 : jsl SoundOther
org $C025ED : jsl SoundStore
org $C03CEB : jsl SoundLoad
org $C04625 : jsl SoundLoad
org $C04663 : jsl SoundLoad

org $F53900
SoundOther:
    lda.l !OPT : and.b #$01 : eor.b #$01
    rtl
SoundLoad:
    lda.l !OPT : and.b #$01
    rtl
SoundStore:                     ; keeps the dash bit
    pha
    lda.l !OPT : and.b #$80 : ora $01,s : sta.l !OPT
    pla
    rtl

DashEnter:                      ; the row counter $1D5F stays on the message window (two choices as well)
    lda.b #$03 : sta.w $1D5F
    lda.l !OPT : asl : lda.b #$00 : rol : sta.w $1D5E
    lda.b #$0E : sta.w $1D5B
    rtl

DashRow:                        ; $1D74 = direction pressed, $00DC = buttons pressed, $1D5E = word under the cursor
    jsl DashColour
    lda.w $00DC : and.b #$80 : beq .notA
    lda.b #$02 : jsl $C0A421
    lda.l !OPT : and.b #$7F : sta.w $0000
    lda.w $1D5E : beq .store
    lda.b #$80
.store
    ora.w $0000 : sta.l !OPT
.notA
    lda.w $1D74 : bit.b #$08 : beq .notUp
    lda.b #$03 : sta.w $1D5F
    lda.b #$01 : sec : sbc.l $7E5059 : sta.w $1D5E
    lda.b #$0A : sta.w $1D5B
    rtl
.notUp
    bit.b #$04 : beq .notDown
    lda.b #$04 : sta.w $1D5F
    stz.w $1D5E
    lda.b #$0C : sta.w $1D5B
    rtl
.notDown
    lda.w $00DC : and.b #$09 : beq .stay
    lda.b #$03 : jsl $C0A421
    lda.b #$16 : sta.w $1D5B
    rtl
.stay
    jsl DashColour
    ldx.w #!NRML : ldy.w #6
    lda.w $1D5E : beq .mark
    ldx.w #!AUTO : ldy.w #4
.mark                           ; the word under the cursor, as $C029A5
.cell
    lda.l $7E2001,x : and.b #$1C : cmp.b #$0C : beq .grey
    lda.b #$04 : bra .put
.grey
    lda.b #$10
.put
    sta.w $000A
    lda.l $7E2001,x : and.b #$E3 : ora.w $000A : sta.l $7E2001,x
    lda.l $7E2041,x : and.b #$E3 : ora.w $000A : sta.l $7E2041,x
    inx #2 : dey : bne .cell
    inc.w $009B
    rtl

DashColour:                     ; the chosen word white, the other grey
    lda.l !OPT : and.b #$80 : beq .n
    lda.b #$0C
.n
    ldx.w #!NRML : ldy.w #6 : jsr .word
    lda.l !OPT : and.b #$80 : eor.b #$80 : beq .a
    lda.b #$0C
.a
    ldx.w #!AUTO : ldy.w #4 : jsr .word
    inc.w $009B
    rtl
.word
    sta.w $000A
.cell
    lda.l $7E2001,x : and.b #$E3 : ora.w $000A : sta.l $7E2001,x
    lda.l $7E2041,x : and.b #$E3 : ora.w $000A : sta.l $7E2041,x
    inx #2 : dey : bne .cell
    rts
assert pc() <= $F53C00
