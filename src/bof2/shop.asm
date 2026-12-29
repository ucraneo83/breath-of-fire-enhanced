; Breath of Fire II - Enhanced: in a shop for weapons and armour, how much better or worse than what is worn. New code.
; The game lights the faces of those who can wear the thing under the cursor (C3:A004, once for each of the four). Here the
; difference is written over the lower half of a lit face, or "=" when nothing changes. The faces are sprites; the text's layer
; lies in front of them. An arrow up is better, an arrow down worse. (After buying, the game itself shows the value before and after: C3:EEA7.)
hirom
!SHOP = $F5E000
!V    = $7E4BC0                 ; work: +0 the difference, +2 the sign, +4 the cell
!WHO  = $0002                   ; which of the four
!REC  = $0000                   ; his record, counted from $7E5000
!THING = $1B

assert read4($C3A079) == $C0B89922 && read4($C3A051) == $078D30A9, "faces of the shop differ"
assert read4(!SHOP) == 0, "place not free"

org $C3A079 : jsl Faces         ; was JSL $C0B899: the face's colours. $0007 = $30: dark
assert read4($C3D6EB) == $220050A2 && read2($C3D6EF) == $974A, "Buy / Sell differs"
org $C3D6EE : jsl BuySell       ; was JSL $C0974A: the menu's text, also when one comes back to it

; three signs in the places of umlauts, which no English text has (letters of the menus, $D76100 + 16 * tile)
assert read4($D76FA0) == 0 && read4($D76FB0) == 0 && read4($D76FC0) == 0, "places in the font differ"
org $D76FA0 : db $00,$00,$FF,$FF,$FF,$81,$FF,$FF,$FF,$81,$FF,$FF,$00,$00,$00,$00
org $D76FB0 : db $18,$18,$3C,$24,$7E,$42,$FF,$81,$FF,$E7,$3C,$24,$3C,$24,$3C,$3C
org $D76FC0 : db $3C,$3C,$3C,$24,$3C,$24,$FF,$E7,$FF,$81,$7E,$42,$3C,$24,$18,$18
!EQUAL = $20EA
!UP = $20EB
!DOWN = $20EC

org !SHOP
Faces:                          ; A 8 bits, X/Y 16, any data bank
    jsl $C0B899
    php : phx : phy : phb
    rep #$10 : sep #$20
    lda.b #$7E : pha : plb
    lda.l $7E0000+!WHO : and.b #$03 : rep #$20 : and.w #$0003 : asl : tax
    lda.l .cells,x : sta.w !V+4 : tax
    lda.w #$2003                                    ; empty: four cells in two lines
    sta.w $2000,x : sta.w $2002,x : sta.w $2004,x : sta.w $2006,x
    sta.w $2040,x : sta.w $2042,x : sta.w $2044,x : sta.w $2046,x
    sep #$20
    lda.w $00C6 : ora.b #$08 : sta.w $00C6          ; the text's layer in front of the sprites, as in a battle (this screen has it off; every
    inc.w $009B                                     ; screen sets its own when it begins)
    lda.l $7E0007 : cmp.b #$30 : bne + : jmp .end
+   lda !THING : cmp.b #$5C : bcs + : jmp .end      ; not a thing to wear
+   jsr Power : sta.w !V : stz.w !V+1
    ; the place it is worn in: 0 weapon, 2, 4, 6 the kinds of armour, as C3:F8DF
    ldy.w #0
    lda !THING : cmp.b #$B2 : bcc .worn
    rep #$20 : and.w #$00FF : asl #4 : tax : sep #$20
    lda.l $C7000F,x : ldy.w #6 : asl : bcs .worn
    ldy.w #2 : asl : bcs .worn
    ldy.w #4
.worn
    rep #$20 : tya : clc : adc.w !REC : tax : sep #$20
    lda.w $5016,x : beq .none
    jsr Power
.none
    sta.w !V+2 : stz.w !V+3
    rep #$20
    lda.w !V : sec : sbc.w !V+2 : beq .same : bmi .less
    ldx.w #!UP : bra .sign
.less
    eor.w #$FFFF : inc : ldx.w #!DOWN : bra .sign
.same
    ldx.w !V+4 : inx #6 : lda.w #!EQUAL : sta.w $2040,x : bra .done
.sign
    stx.w !V+2
    ldx.w !V+4 : inx #6                             ; from the right
.digit
    ldy.w #0
-   cmp.w #10 : bcc + : sbc.w #10 : iny : bra -     ; A = the last digit, Y = the rest
+   ora.w #$0030 : jsr Char
    dex #2 : tya : bne .digit
    lda.w !V+2 : sta.w $2040,x
.done
    sep #$20
.end
    plb : ply : plx : plp : rtl
.cells dw 17*64+2,17*64+10,21*64+2,21*64+10

BuySell:                        ; X = the text's number: first take our numbers away
    php : phx : rep #$30
    ldx.w #14
    lda.w #$2003
-   sta.l $7E2000+17*64+2,x : sta.l $7E2000+18*64+2,x : sta.l $7E2000+21*64+2,x : sta.l $7E2000+22*64+2,x
    dex #2 : bpl -
    plx : plp : jml $C0974A

Power:                          ; A = item -> A = its power
    rep #$20 : and.w #$00FF : asl #4 : tax : sep #$20
    lda.l $C7000E,x : rts

Char:                           ; A 16 bits = the sign, X = the cell: its two halves from the game's table; keeps X and Y
    phy : phx : asl #2 : tax
    lda.w !V+2 : and.w #$1C00 : ora.w #$2000 : sta.w !V+6      ; in the sign's colour
    lda.l $C185A1,x : ora.w !V+6 : pha
    lda.l $C185A3,x : ora.w !V+6 : tay
    pla : plx : sta.w $2000,x : tya : sta.w $2040,x
    ply : rts
assert pc() <= $F5F000
