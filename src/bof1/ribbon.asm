; Breath of Fire - Enhanced: the ENHANCED ribbon under the title's logo. New code; the picture is our own
; and uses the colours of the logo (its palette 1), so it appears with the logo.
; The title is a list of small steps in bank $8F. Step $F086 turns the logo's layer on; the screen is black until
; then, so the tiles and the map cells go in right there. BG1 is empty below the logo.
!VTILE = $2200                  ; free video memory (word address), tile $220

assert read4($8FF086) == $B98D05A9 && read1($8FF08A) == $00, "title step differs"
assert read4($8FF119) == $B98D07A9 && read1($8FF11D) == $00, "title step differs (START pressed early)"
assert read2($8BD31C) == $4E8B, "PRESS START differs"

org $8FF086 : jsl Ribbon : nop
org $8FF119 : jsl RibbonAll : nop       ; START pressed during the opening: the whole title at once
org $8BD31C : dw $4EAB                  ; PRESS START one row lower

org $B68000                     ; the ROM is enlarged from 1.5 to 2 MB; this part was not there
incsrc "../../build/ribbon_bof1.asm"

RibbonAll:
    jsl Ribbon
    lda.b #$07 : sta.w $00B9                    ; what stood there: all layers on
    rtl

Ribbon:                         ; A 8 bits, X/Y 16
    php : phb : phk : plb
    stz.w $4200                                 ; the frame code uses the same DMA channel
    lda.b #$80 : sta.w $2100 : sta.w $2115
    ldx.w #!VTILE : stx.w $2116
    ldx.w #$1801 : stx.w $4300
    ldx.w #RibTiles : stx.w $4302
    lda.b #bank(RibTiles) : sta.w $4304
    ldx.w #!RibTileBytes : stx.w $4305
    lda.b #$01 : sta.w $420B
    ldx.w #0
    rep #$20
.run
    lda.w RibRuns,x : beq .done
    sta.w $2116
    lda.w RibRuns+2,x : tay
    inx #4
.cell
    lda.w RibRuns,x : sta.w $2118
    inx #2 : dey : bne .cell
    bra .run
.done
    sep #$20
    lda.w $00B7 : sta.w $2100                   ; the game's own values again
    lda.w $4210                                 ; no late frame interrupt
    lda.w $00CF : ora.b #$80 : sta.w $4200
    lda.b #$05 : sta.w $00B9                    ; what stood here: the logo's layer on
    plb : plp
    rtl
assert pc() <= $B6FFFF
