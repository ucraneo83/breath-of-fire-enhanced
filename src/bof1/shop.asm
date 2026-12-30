; Breath of Fire - Enhanced: in a shop for weapons and armour, how much better or worse than what is worn, while one chooses. New code.
; The game lights the faces of those who can wear the thing under the cursor (87:F8D0) and shows the values before and after only under
; "trade in" (87:F4DA). Here the difference stands in the empty line under each lit face: an arrow up or down and a number, or "=".
!SHOP   = $B7D000
!ITEM   = $7EFE40               ; work: +0 the record of the thing. No code and none of 707 saved states touches this place (up to build 13 it was $7E4FF0,
                                ; the end of a buffer the game fills with tiles)
!DIFF   = $7EFE42
!SIGN   = $7EFE44
!CELL   = $7EFE46
!COUNT  = $7EFE48
!MARK   = $7EFE4A               ; $B0F1: an item is being chosen (anything else after power on)
!BRIGHT = $00B7                 ; the game's copy of the brightness
!KINDS  = $8192F2               ; for every kind: start of its table in bank A7, bytes for each item
!FACES  = $81FD80               ; places of the eight faces in the text's buffer $7E2000
!TILE   = $11                   ; thirteen places of the letters no text uses: 16 * tile in video memory, 16 colours

assert read4($87F852) == $A7000CBF && read4($87F929) == $80815C22, "shop differs"
assert read4(!KINDS) == $000EF200 && read4(!FACES) == $032A01EA, "tables of the shop differ"

org $87F852 : jsl Choose        ; was LDA $A7000C,X; X = the thing's record
org $87F929 : jsl Shown         ; was JSL $80815C: the faces are drawn

org !SHOP
Choose:
    rep #$20 : txa : sta.l !ITEM : lda.w #$B0F1 : sta.l !MARK : sep #$20
    lda.l $A7000C,x : rtl

Shown:                          ; A 8 bits, X/Y 16; A = 1 for $80815C. $0010 = 0: the shop's column of faces, not another screen's
    pha
    lda.w $0010 : beq + : jmp .out
+   phx : phy : phb : php
    phk : plb
    rep #$30
    ldx.w #14                                       ; the empty line under each of the eight places
.clear
    txa : and.w #$0006 : cmp.w #$0006 : beq .frame              ; under the lowest there is the window's frame
    phx : lda.l !FACES,x : tax : lda.w #$2003
    sta.l $7E2100,x : sta.l $7E2102,x : sta.l $7E2104,x : sta.l $7E2106,x
    plx
.frame
    dex #2 : bpl .clear
    lda.l !MARK : cmp.w #$B0F1 : beq +
    jsr Letters : jmp .end                          ; the screen begins, or one goes back to its icons
+   lda.w #0 : sta.l !COUNT : ldy.w #$1000
.hero
    lda.l !COUNT : asl : tax : lda.l !FACES,x : clc : adc.w #$0106 : sta.l !CELL     ; from the right
    txa : and.w #$0006 : cmp.w #$0006 : bne +
    lda.l !CELL : sec : sbc.w #$0040 : sta.l !CELL              ; the lowest: over the face's last line
+
    jsr Differ : bcs .next
    lda.l !CELL : tax
    lda.l !DIFF : beq .same : bmi .less
    pha : lda.w #$2000+!TILE+10 : bra .sign
.less
    eor.w #$FFFF : inc : pha : lda.w #$2000+!TILE+11
.sign
    sta.l !SIGN : pla
    phy
.digit
    ldy.w #0
-   cmp.w #10 : bcc + : sbc.w #10 : iny : bra -     ; A = the last digit, Y = the rest
+   clc : adc.w #$2000+!TILE : sta.l $7E2000,x
    dex #2 : tya : bne .digit
    ply
    lda.l !SIGN : sta.l $7E2000,x : bra .next
.same
    lda.w #$2000+!TILE+12 : sta.l $7E2000,x
.next
    tya : clc : adc.w #$00A0 : tay
    lda.l !COUNT : inc : sta.l !COUNT : cmp.w #8 : bcs .end
    lda.w $0048,y : and.w #$0040 : bne .end
    lda.w $0000,y : and.w #$00FF : beq .end
    jmp .hero
.end
    rep #$20 : lda.w #0 : sta.l !MARK
    plp : plb : ply : plx
.out
    pla : jml $80815C

Differ:                         ; A/X/Y 16, Y = the hero. Carry clear: !DIFF = power of the thing - power of what he wears in its place
    lda.w $000E,y : and.w #$0007 : tax : lda.l $819ACA,x : and.w #$00FF : pha
    lda.l !ITEM : tax : pla : and.l $A7000C,x : and.w #$00FF : bne .no
    lda.l $A7000A,x : and.w #$FF00 : cmp.w #$0300 : beq .weapon      ; byte $B: 3 a weapon, 4 armour
    lda.l $A70008,x : and.w #$000F
    cmp.w #$0002 : beq .head : cmp.w #$0004 : beq .body : cmp.w #$0008 : beq .arm
.no
    sec : rts
.weapon
    lda.w $0068,y : bra .worn
.arm
    lda.w $006A,y : bra .worn
.body
    lda.w $006C,y : bra .worn
.head
    lda.w $006E,y
.worn                           ; number, kind in the upper half of the second byte
    pha : lda.l $A7000F,x : and.w #$00FF : sta.l !DIFF
    pla : beq .yes
    pha : xba : and.w #$0030 : lsr #2 : tax
    lda.l !KINDS,x : pha                            ; 16 bytes each: weapons and armour
    lda.l !KINDS+2,x : and.w #$00FF : cmp.w #16 : bne .odd
    lda $03,s : and.w #$00FF : asl #4 : clc : adc $01,s : tax
    lda.l $A7000F,x : and.w #$00FF : eor.w #$FFFF : sec : adc.l !DIFF : sta.l !DIFF
    pla : pla
.yes
    clc : rts
.odd
    pla : pla : sec : rts

Letters:                        ; A/X/Y 16: our ten small digits and three signs into video memory. The frame interrupt needs its whole pause, so this
    sep #$20                                        ; comes right after it: the first lines of one picture stay dark (nothing is there)
-   lda.w $4212 : bmi -
-   lda.w $4212 : bpl -
    nop #8
    lda.b #$80 : sta.w $2100 : sta.w $2115
    ldx.w #16*!TILE : stx.w $2116
    ldx.w #$1801 : stx.w $4300
    ldx.w #.signs : stx.w $4302 : lda.b #bank(.signs) : sta.w $4304
    ldx.w #13*32 : stx.w $4305
    lda.b #1 : sta.w $420B
    lda.w !BRIGHT : sta.w $2100
    rep #$20 : rts
.signs
    dw $81FF,$99FF,$99FF,$99FF,$99FF,$99FF,$81FF,$FFFF : dw 0,0,0,0,0,0,0,0
    dw $E7FF,$87FF,$E7FF,$E7FF,$E7FF,$E7FF,$81FF,$FFFF : dw 0,0,0,0,0,0,0,0
    dw $81FF,$F9FF,$F9FF,$81FF,$9FFF,$9FFF,$81FF,$FFFF : dw 0,0,0,0,0,0,0,0
    dw $81FF,$F9FF,$F9FF,$81FF,$F9FF,$F9FF,$81FF,$FFFF : dw 0,0,0,0,0,0,0,0
    dw $99FF,$99FF,$99FF,$81FF,$F9FF,$F9FF,$F9FF,$FFFF : dw 0,0,0,0,0,0,0,0
    dw $81FF,$9FFF,$9FFF,$81FF,$F9FF,$F9FF,$81FF,$FFFF : dw 0,0,0,0,0,0,0,0
    dw $81FF,$9FFF,$9FFF,$81FF,$99FF,$99FF,$81FF,$FFFF : dw 0,0,0,0,0,0,0,0
    dw $81FF,$F9FF,$F9FF,$E7FF,$E7FF,$E7FF,$E7FF,$FFFF : dw 0,0,0,0,0,0,0,0
    dw $81FF,$99FF,$99FF,$81FF,$99FF,$99FF,$81FF,$FFFF : dw 0,0,0,0,0,0,0,0
    dw $81FF,$99FF,$99FF,$81FF,$F9FF,$F9FF,$81FF,$FFFF : dw 0,0,0,0,0,0,0,0
    dw $EFFF,$C7FF,$83FF,$01FF,$C7FF,$C7FF,$C7FF,$FFFF : dw 0,0,0,0,0,0,0,0
    dw $C7FF,$C7FF,$C7FF,$01FF,$83FF,$C7FF,$EFFF,$FFFF : dw 0,0,0,0,0,0,0,0
    dw $FFFF,$83FF,$83FF,$FFFF,$83FF,$83FF,$FFFF,$FFFF : dw 0,0,0,0,0,0,0,0
assert pc() <= $B7E000
