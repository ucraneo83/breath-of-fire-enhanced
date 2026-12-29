; Breath of Fire II - Enhanced: the ENHANCED ribbon under the title's logo. New code; the picture is our own and uses the colours of
; the original logo. The title belongs to the retranslation's own program, which runs before the game (C0:EB98): a list of steps
; (C0:F5EA, the step in $08; $1A loads the title, $1B shows it, $1C and $1D leave it). It uses no sprites, so the ribbon is 22 sprites.
hirom
!TILES  = $2E00                 ; video memory, word address: between the logo's tiles and the small letters
!OAM    = $7E0320               ; the ribbon's sprites; in the program's copy of the colours, of which sprites 1-7 use none
!LOGO   = $C802E0               ; the logo's palette
!RIBFREE = $F58000

assert read4($C0FA43) == $8E00A4A2 && read2($C0FA47) == $0034, "loading of the title differs"
assert read4($C0EE4F) == $2C8D0CA5 && read1($C0EE53) == $21, "frame interrupt of the title differs"
assert read4(!LOGO) == $4F1B08C9 && read4(!RIBFREE) == 0, "logo's colours or place differ"

org $C0FA43 : jsl RibLoad : nop #2      ; 6 bytes: LDX #$00A4 / STX $0034
org $C0EE4F : jsl RibLayers : nop       ; 5 bytes: LDA $0C / STA $212C

org !RIBFREE
incsrc "../../build/ribbon_bof2.asm"

RibLoad:                        ; the end of step $1A; A 8 bits, X/Y 16
    ldx.w #$00A4 : stx.w $0034                      ; what stood here
    php : phb : rep #$10 : sep #$20
    lda.b #$80 : pha : plb
    stz.w $4200                                     ; no frame interrupt while we use its DMA channel
    lda.b #$80 : sta.w $2100
    lda.b #$01 : sta.w $2101                        ; sprites 8 and 16, tiles from $2000
    lda.b #$80 : sta.w $2115
    ldx.w #!TILES : stx.w $2116
    ldx.w #$1801 : stx.w $4300
    ldx.w #RibSheet : stx.w $4302 : lda.b #bank(RibSheet) : sta.w $4304
    ldx.w #4096 : stx.w $4305
    lda.b #1 : sta.w $420B
    ldx.w #0 : stx.w $2102
    ldx.w #$0400 : stx.w $4300
    ldx.w #RibOam : stx.w $4302 : lda.b #bank(RibOam) : sta.w $4304
    ldx.w #544 : stx.w $4305
    lda.b #1 : sta.w $420B
    lda.w $000E : sta.w $2100
    lda.w $4210
    lda.b #$81 : sta.w $4200
    plb : plp : rtl

RibLayers:                      ; in the frame interrupt, every frame: A 8 bits, X 16, dp 0
    lda $08 : cmp.b #$1B : bcc .no : cmp.b #$1E : bcs .no
    rep #$20 : ldx.w #30
-   lda.l !LOGO,x : sta.l $7E0300,x : dex #2 : bpl -       ; sprite palette 0 in the program's copy of the colours
    sep #$20
    lda.b #117 : sec : sbc $34 : sta.l !OAM+88                 ; the logo comes up from below ($34 = how far it is moved): with it
    clc : adc.b #16 : sta.l !OAM+89
    ldx.w #87
-   lda.l RibOam,x : sta.l !OAM,x : dex : bpl -
    ldx.w #40
-   lda.l !OAM+88 : sta.l !OAM+1,x : lda.l !OAM+89 : sta.l !OAM+45,x : dex #4 : bpl -
    ldx.w #0 : stx.w $2102
    ldx.w #$0400 : stx.w $4300 : ldx.w #!OAM : stx.w $4302 : lda.b #bank(!OAM) : sta.w $4304 : ldx.w #88 : stx.w $4305
    lda.b #1 : sta.w $420B
    lda $0C : ora.b #$10 : bra .set
.no
    lda $0C
.set
    sta.w $212C
    rtl
assert pc() <= $F5A000
