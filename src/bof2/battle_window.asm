; Breath of Fire II - Enhanced: the party's faces and HP / AP bars of the Game Boy Advance version in the SNES battle
; window. New code; the faces are made from the user's own GBA ROM when the patch is built (tools/faces_data_bof2.py).
;
; The game goes on drawing its window into its own buffer ($7E2000), untouched. While the status window is in there (its
; "HP" / "AP" heads), a copy of the window's lines is laid out anew and sent to video memory right after the game's:
;   IrqHook    at the split above the window: shows BG1 (the faces) below it too, and lays the copy out if something changed
;   NmiBefore  before the game's upload: waits until the copy is ready; sends the faces when they are new
;   NmiAfter   after it: sends the copy, and sets the window's line table (8 lines number, 4 lines bar) or gives it back
; Faces: BG1, two faces in a palette (2 and 3). Below the split BG1 gets a map of its own ($2C00, tiles $2C8-$2DF: no
; battle background or effect loads anything at $2C60-$2FFF) and the two palettes; the next frame interrupt, and the
; game's own upload of all colours in each, give the battle picture its map, scroll and colours back.
; Layout (one face is 24 lines: number 8, bar 4, number 8, bar 4): docs/BATTLE-WINDOW.md

!M      = $B0F2                 ; "yes" in the words below, which hold anything after power on
!OV     = $4800                 ; bank $7E, not used by the game: lines 19-29 of the window, 64 bytes each
!VAL    = $4AC0                 ; scroll values for the line table
!S      = $4B00
!MODE   = !S+0                  ; !M: our layout is on the screen
!READY  = !S+2                  ; !M: the copy is complete
!FDONE  = !S+4                  ; !M: the faces are in video memory
!FACES  = !S+6                  ; 3-1: what is still to be sent, a part a frame (all at once takes too long)
!WAIT   = !S+8
!SEEN   = !S+10                 ; the game's "changed" counter when the copy was made
!OFF    = !S+12                 ; where our part of the line table begins
!SUM    = !S+14
!MENU   = !S+16                 ; 1: the command menu is open; 2: the window with the enemy's bar
!REC    = !S+18
!POS    = !S+20
!P      = !S+22
!CUR    = !S+24
!MAX    = !S+26
!Q      = !S+28
!CELL   = !S+30
!IDS    = !S+32                 ; the four faces ($FF: nobody), 4 bytes, and those in video memory
!OLDIDS = !S+36
!HI     = !S+40                 ; 4 words: the colour of the name: not 0 = this one is meant, and the numbers take it
!SRC    = !S+48                 ; 4 x (address, bank)
!A1     = !S+64
!B1     = !S+66
!LO     = !S+68
!HI1    = !S+70
!SC1    = !S+72                 ; the game's BG1SC
!PAL    = !S+128                ; 64 bytes: the two palettes
!SAVED  = !S+80                 ; the game's line table, 38 bytes
!DIGIT  = !S+118                ; the cell of a 0 in the member's colour
!SPLIT  = !S+120                ; 1: the split of this very picture is going on (0 when the next frame has begun)

assert read4($C01182) == $2F309BA5 && read2($C01186) == $2DF0, "window upload differs"
assert read4($C011AE) == $0B8D01A9 && read1($C011B3) == $64, "window upload end differs"
assert read4($C01619) == $9C21119C, "split code differs"
assert read4($C00FAC) == $104210AD && read1($C00FB0) == $FB, "frame interrupt differs"
assert read4($C185C0) == 0 && read4($C185C4) == 0 && read4($C6A950) == 0 && read4($C6A954) == 0, "free space is in use"
assert read4($F30000) == 0 && read4($F52800) == 0 && read4($F53800) == 0, "free space is in use"

org $C01182 : jsl NmiBefore : db $B0,$2D            ; bcs $C011B5: no upload now
org $C011AE : jsl NmiAfter : nop #3
org $C01619 : jsl IrqHook : nop #2
org $C00FAC : jsl NmiFirst : nop
; the retranslation ends the split with the text's layer alone (C0:FDA7: LDA #$04 / STA $00212C); ours needs the faces' layer too
assert read4($C0FD9D) == $7E03E1AF && read4($C0FDA1) == $308F0F29 && read4($C0FDA5) == $04A90021 && read4($C0FDA9) == $00212C8F, "end of the split differs"
org $C0FD9D : jsl Layers : bra + : nop #10
+
assert pc() == $C0FDAD, "end of the split differs"
; its table for the picture layer's height (HDMA channel 6, $7EFE40): two entries for the battle picture, one for the window's lines
; (156-211: 203, a place with nothing on it, for the picture is not to be seen there) and one for the lines below. While OUR window is
; shown the last two are 0, for the faces are on this layer (their map has nothing below them); with any other window they stay the
; game's. (Up to build 13 they were 0 always: where the battle picture is a moving one, as in the whale's stomach, its second picture,
; kept below the first, flickered through the other windows.) The routine that builds the table is replaced as a whole, so that the
; HDMA never meets a half-made one
assert read4($C8C73A) == $BF0010A2 && read4($C8C742) == $CA7EFE3F && read4($C8C74D) == $7EFE418F && read4($C8C758) == $6020E27E, "table of the picture layer differs"
assert read4($C6AC5C) == $1D00007F && read4($C6AC60) == $CB380000 && read4($C6AC64) == $00001000 && read4($C6AC68) == 0, "values of the picture layer differ"
org $C8C73A : jsl PictureTable : rts
; the blue of its battle window is added to the picture layer too (math $23 for the lines of the window): not to ours
!line = 2
while !line < 33
    assert read1($C6AAF1+3*!line) == 2 && read1($C6AAF2+3*!line) == $23, "table of the window's colours differs"
    org $C6AAF2+3*!line : db $22
    !line #= !line+1
endwhile

; the game sets BG1SC in twelve places: remember what it is
org $C185C0
Sc1:
    sta.w $2107 : sta.l $7E0000+!SC1 : rts
macro sc1(a)
    assert read2(<a>) == $078D && read1(<a>+2) == $21, "BG1SC differs"
    org <a> : jsr Sc1
endmacro
%sc1($C105FA)
%sc1($C10661)
%sc1($C12657)
%sc1($C12810)
%sc1($C12AD4)
%sc1($C12AF4)
%sc1($C12B03)
%sc1($C135AA)
%sc1($C14123)
%sc1($C14190)
org $C6A950
    sta.w $2107 : sta.l $7E0000+!SC1 : rts
org $C64ECE : jsr $A950
org $C64F58 : jsr $A950

org $F30000 : incbin "../../build/faces_bof2.bin":$0..$10000
org $F40000 : incbin "../../build/faces_bof2.bin":$10000..$20000
org $F50000 : incbin "../../build/faces_bof2.bin":$20000..$22800

org $F52800
Status:                         ; carry: the status window is in the game's buffer (A 8 bits)
    lda.l $7E24D0 : cmp.b #$6B : bne .no
    lda.l $7E24D2 : cmp.b #$6C : bne .no
    lda.l $7E24D8 : cmp.b #$6E : bne .no
    sec : rts
.no clc : rts

; ---------------------------------------------------------------------------------------------------- interrupts
NmiFirst:                       ; also when the main program is late; A 8 bits, X/Y 16, dp 0
-   lda.w $4210 : bpl -                             ; what stood here
    lda.b #0 : sta.l $7E0000+!SPLIT                 ; (this may interrupt the copy in the split of the picture before)
    rep #$20 : lda.l $7E0000+!MODE : cmp.w #!M : sep #$20 : bne .out
    lda.l $7E0000+!SC1 : sta.w $2107
    lda.b $C9 : sta.w $210D : lda.b $CA : sta.w $210D
    lda.b $CB : sta.w $210E : lda.b $CC : sta.w $210E
.out
    rtl

NmiBefore:                      ; A 8 bits, X 16, dp 0; out: carry = no upload this time
    lda.b $9B : beq .skip : bmi .skip
    jsr Status : bcc .go
    rep #$20 : lda.l $7E0000+!READY : cmp.w #!M : sep #$20 : beq .ready
    lda.l $7E0000+!WAIT : inc : sta.l $7E0000+!WAIT : cmp.b #6 : bcc .skip     ; never wait for long
.go
    lda.b #0 : sta.l $7E0000+!WAIT
    clc : rtl
.ready
    lda.l $7E0000+!FACES : beq .go
    phx : phy : pha
    jsr FacesUp
    pla : dec : sta.l $7E0000+!FACES : bne +
    rep #$20 : lda.w #!M : sta.l $7E0000+!FDONE : sep #$20
+   ply : plx
.skip
    sec : rtl

NmiAfter:                       ; the same; the game's DMA is set up, but not started
    phx : phy
    jsr Status : bcs + : jmp .off
+
    rep #$20 : lda.l $7E0000+!READY : cmp.w #!M : sep #$20 : beq + : jmp .late
+
    ldx.w #19*64 : stx.w $4305                      ; the game's lines above the window only: less to send than
    lda.b #1 : sta.w $420B                          ; without us, or the window's effects miss the frame's start
    ldx.w #$5C00+19*32 : stx.w $2116
    ldx.w #!OV : stx.w $4302
    ldx.w #10*64 : stx.w $4305
    lda.b #1 : sta.w $420B
    ldx.w #$5C00+30*32 : stx.w $2116                ; the last bar, shown under the last number, from line 30
    ldx.w #64 : stx.w $4305
    lda.b #1 : sta.w $420B
    ; and line 29 empty: it follows the frame, for the lines below the window. (Up to build 13 the empty line had a scroll value of
    ; its own from line 216 on; some spells stop the line tables before that, and the last bar showed there again)
    ldx.w #$5C00+29*32 : stx.w $2116
    lda.b #$09 : sta.w $4300
    ldx.w #Zero : stx.w $4302 : lda.b #bank(Zero) : sta.w $4304
    ldx.w #64 : stx.w $4305
    lda.b #1 : sta.w $420B
    jsr TableOurs
    rep #$20 : lda.w #!M : sta.l $7E0000+!MODE
    lda.w #0 : sta.l $7E0000+!READY                 ; sent
    jsr PictureHere : bne +
    lda.w #0 : sta.l $7EFE47 : sta.l $7EFE4A
+   sep #$20
    lda.b $9B : cmp.l $7E0000+!SEEN : bne .again
    stz.b $9B : bra .out
.late
    lda.b #1 : sta.w $420B
    jsr TableGame
.again                          ; changed since the copy was made: once more
    lda.b #1 : sta.b $9B : bra .out
.off
    lda.b #1 : sta.w $420B
    jsr TableGame : stz.b $9B
.out
    ply : plx
    rtl

IrqHook:                        ; A 8 bits, X/Y 16, dp anything; line 151 of 224 has begun
    lda.b #1 : sta.l $7E0000+!SPLIT
    rep #$20 : lda.l $7E0000+!MODE : cmp.w #!M : sep #$20 : bne .game
    ; first, for there is little time: palettes 2 and 3, below, at the window's first lines. The main
    ; program does not use DMA channel 0 while interrupts are on (the frame interrupt does).
    ldx.w #$2200 : stx.w $4300
    ldx.w #!PAL : stx.w $4302
    lda.b #$7E : sta.w $4304
    lda.w $213F : lda.w $2137 : lda.w $213D : cmp.b #152 : bcs .now         ; the line; usually 152 by now
-   bit.w $4212 : bvc -
-   bit.w $4212 : bvs -
.now
    stz.w $210D : stz.w $210D : stz.w $210E : stz.w $210E
    lda.b #$2C : sta.w $2107
    stz.w $212E                                     ; the opening wipe is for the picture above
    stz.w $2111 : stz.w $2111                       ; what stood here
    ; the colours, 16 bytes in each of four horizontal blanks (lines 152-155, the window's frame): with the screen switched off
    ; for them, as up to build 13, an exact emulator shows half of the frame's first line black
    lda.b #32
.part
    pha
    ldx.w #16 : stx.w $4305
-   bit.w $4212 : bvs -
-   bit.w $4212 : bvc -
    sta.w $2121
    lda.b #1 : sta.w $420B
    pla : clc : adc.b #8 : cmp.b #64 : bne .part
    jsr Status : bcc .out                           ; (another window: the faces stay off)
    lda.b #$05 : sta.w $212C                        ; BG3 and BG1
    bra .laid
.game
    stz.w $2111 : stz.w $2111
    lda.b #$04 : sta.w $212C                        ; the retranslation's end of the split does this, but only after our
    jsr Status : bcc .out                           ; long copy: the battle picture stood in the window until then
.laid
    lda.l $7E03E1 : and.b #$0F : sta.w $2130        ; the same
    lda.w $009B : beq .out : bmi .out
    ; a finished copy goes out first, before the next one is begun. In a fight with much going on (Munmar) it is ready only after
    ; the frame's end; begun again in every frame, it was never sent
    rep #$20 : lda.l $7E0000+!READY : cmp.w #!M : sep #$20 : beq .out
    jsr Compose
.out
    rtl

Layers:                         ; A 8 bits; any data bank; instead of the game's $2130 and $212C at the end of the split
    lda.l $7E0000+!SPLIT : beq .no                  ; too late: this would hit the middle of the next picture
    lda.l $7E03E1 : and.b #$0F : sta.l $002130
    rep #$20 : lda.l $7E0000+!MODE : cmp.w #!M : sep #$20 : bne .text
    jsr Status : bcc .text
    lda.b #$05 : bra .set
.text
    lda.b #$04
.set
    sta.l $00212C
    ; the frame's interrupt may have come between the question above and here (after a long copy; with the same digits in the window that
    ; is so in every picture): then this was the next picture's, which stood there without heroes. Its values once more
    lda.l $7E0000+!SPLIT : bne .no
    lda.l $7E00C7 : sta.l $00212C
    lda.l $7E03E1 : sta.l $002130
.no rtl

; ---------------------------------------------------------------------------------------------------- the line table
; the window's scroll table (HDMA channel 7, $7E3C00): count, pointer; ours replaces it from line 151 on
TableOurs:
    ldx.w #0 : lda.b #0
.sum
    sta.l $7E0000+!SUM
    lda.l $7E3C00,x : beq .no : and.b #$7F : clc : adc.l $7E0000+!SUM
    inx #3 : cmp.b #151 : bcc .sum : bne .no
    lda.l $7E3C00,x : cmp.b #5 : beq .no            ; it is there
    phb : lda.b #$7E : pha : plb
    rep #$20
    txa : sta.w !OFF
    ldy.w #0
.copy
    lda.w $3C00,x : sta.w !SAVED,y
    phx : tyx : lda.l Lines,x : plx : sta.w $3C00,x
    inx #2 : iny #2 : cpy.w #38 : bne .copy
    ldx.w #18
.val
    lda.l Values,x : sta.w !VAL,x : dex #2 : bpl .val
    sep #$20 : plb
.no rts

TableGame:                      ; also: our layout is off
    rep #$20 : lda.l $7E0000+!MODE : cmp.w #!M : bne .off
    phb : pea $7E7E : plb : plb
    ldx.w !OFF : lda.w $3C00,x : and.w #$00FF : cmp.w #5 : bne .gone
    ldy.w #0
.copy
    lda.w !SAVED,y : sta.w $3C00,x : inx #2 : iny #2 : cpy.w #38 : bne .copy
.gone
    plb
    jsr PictureHere : bne .off
    lda.w #203 : sta.l $7EFE47 : lda.l $7E00CB : sta.l $7EFE4A
.off
    lda.w #0 : sta.l $7E0000+!MODE : sta.l $7E0000+!READY : sta.l $7E0000+!FDONE
    sep #$20
    rts

PictureHere:                    ; A 16 bits; Z: the picture layer's table is the game's battle table
    lda.l $7EFE46 : and.w #$00FF : cmp.w #$0038 : bne .no
    lda.l $7EFE49 : and.w #$00FF : cmp.w #$0010
.no rts

PictureTable:                   ; A 8 bits, X/Y 16; out the same, X = 0
    lda.b #$7F : sta.l $7EFE40 : lda.b #$1D : sta.l $7EFE43
    lda.b #$38 : sta.l $7EFE46 : lda.b #$10 : sta.l $7EFE49
    rep #$20
    lda.w #0 : sta.l $7EFE4C : sta.l $7EFE4E
    lda.l $7E00CB : sta.l $7EFE41 : sta.l $7EFE44
.again
    lda.l $7E0000+!MODE : tax : cpx.w #!M : beq .ours
    lda.w #203 : sta.l $7EFE47 : lda.l $7E00CB : sta.l $7EFE4A
    bra .check
.ours
    lda.w #0 : sta.l $7EFE47 : sta.l $7EFE4A
.check                          ; the frame's interrupt may have changed the window meanwhile
    txa : cmp.l $7E0000+!MODE : bne .again
    ldx.w #0 : sep #$20
    rtl

Lines:                          ; from line 151: 37 bytes
    db 5 : dw $3C80             ; 151 the frame (0)
    db 11 : dw !VAL+0           ; 156 a gap and the first number
    db 4 : dw !VAL+2            ; 167 its bar: lines 1-4 of the bar's tiles
    db 8 : dw !VAL+4            ; 171
    db 4 : dw !VAL+6            ; 179
    db 8 : dw !VAL+8            ; 183
    db 4 : dw !VAL+10           ; 191
    db 8 : dw !VAL+12           ; 195
    db 4 : dw !VAL+14           ; 203 the last bar, kept in line 30 of the map
    db 1 : dw !VAL+16           ; 207 an empty line
    db 8 : dw $3C88             ; 208 the frame (15)
    db 40 : dw !VAL+18          ; 216 empty lines: goes on with line 29
    db 0
Values:
    dw 8,9,12,13,16,17,20,37,-49,15

; ---------------------------------------------------------------------------------------------------- the faces
FacesUp:                        ; in vertical blank, A 8 bits = the part, X/Y 16
    pha : lda.b #$80 : sta.w $2115 : pla
    cmp.b #3 : beq .map
    ldx.w #$1801 : stx.w $4300
    cmp.b #2 : beq .left : jmp .right
.map
    ldx.w #$2C00+18*32 : stx.w $2116                ; the faces' map: empty
    ldx.w #$1809 : stx.w $4300
    ldx.w #Zero : stx.w $4302 : lda.b #bank(Zero) : sta.w $4304
    ldx.w #11*64 : stx.w $4305
    lda.b #1 : sta.w $420B
    rts
macro face(who)
    lda.w #$2C80+<who>*$60 : sta.w $2116
    lda.l $7E0000+!SRC+<who>*4 : sta.w $4302
    lda.l $7E0000+!SRC+<who>*4+2 : sta.w $4304      ; the bank; $4305 follows
    lda.w #192 : sta.w $4305
    sep #$20 : lda.b #1 : sta.w $420B : rep #$20
    lda.l $7E0000+!IDS+<who> : and.w #$00FF : cmp.w #$00FF : beq ?none
    !map #= $2C00+(20+floor(<who>/2)*3)*32+2+(<who>&1)*7
    !tile #= $2C8+<who>*6+((2+floor(<who>/2))<<10)
    lda.w #!map : sta.w $2116 : lda.w #!tile : sta.w $2118 : inc : sta.w $2118
    lda.w #!map+32 : sta.w $2116 : lda.w #!tile+2 : sta.w $2118 : inc : sta.w $2118
    lda.w #!map+64 : sta.w $2116 : lda.w #!tile+4 : sta.w $2118 : inc : sta.w $2118
?none:
endmacro
.left
    rep #$20
    %face(0)
    %face(1)
    sep #$20
    rts
.right
    rep #$20
    %face(2)
    %face(3)
    sep #$20
    rts
Zero:
    dw 0

; ---------------------------------------------------------------------------------------------------- the copy
Compose:                        ; A 8 bits, X/Y 16; in the split's interrupt
    phb
    lda.w $009B : sta.l $7E0000+!SEEN
    rep #$30
    lda.w #0 : sta.l $7E0000+!READY
    ldx.w #$24C0 : ldy.w #!OV : lda.w #10*64-1 : mvn $7E,$7E
    ldx.w #12 : lda.w #$200A                        ; the frame instead of the heads
-   sta.w !OV+16,x : dex #2 : bpl -
    ldx.w #0
    lda.w !OV+2*64+30 : and.w #$00FF                ; column 15: the menu's side, or the corner of the enemy's window
    cmp.w #$000B : beq ++ : cmp.w #$0009 : bne +
    inx
++  inx
+   stx.w !MENU
    ldx.w #7*64
.empty
    lda.w #$2003
!col = 1
while !col < 15
    sta.w !OV+64+!col*2,x
    !col #= !col+1
endwhile
    ldy.w !MENU : bne .menu1
while !col < 26
    sta.w !OV+64+!col*2,x
    !col #= !col+1
endwhile
.menu1
    txa : sec : sbc.w #64 : tax : bmi + : jmp .empty
+   ldx.w #62                                       ; the last bar, sent to line 30, shown under the last number
-   lda.w !OV+7*64,x : and.w #$E3FF : sta.w !OV+10*64,x : dex #2 : bpl -

    ldx.w #0
.panel
    stx.w !P
    lda.l Name,x : tay
    lda.w $0000,y : and.w #$1C00 : sta.w !HI,x      ; the game marks who is meant in the name's colour
    lda.w #$00FF : sta.w !CELL
    lda.l Record,x : tay
    lda.w $0000,y : and.w #$00FF : beq .nobody
    lda.w $0096,y : and.w #$00FF : lsr : cmp.w #24 : bcc +
    lda.w $0046,y : and.w #$00FF
+   sta.w !CELL
.nobody
    lda.w !P : lsr : tax
    sep #$20 : lda.w !CELL : sta.w !IDS,x : rep #$20
    cmp.w #$00FF : beq .next                        ; (the high byte is 0: of !CELL's last reading)
    ldx.w !P : jsr Panel
.next
    ldx.w !P : inx #2 : cpx.w #8 : bne .panel

    jsr RightSide
    jsr Pair0
    jsr Pair1
    lda.w !IDS : cmp.w !OLDIDS : bne .new
    lda.w !IDS+2 : cmp.w !OLDIDS+2 : bne .new
    lda.w !FDONE : cmp.w #!M : beq .same
    lda.w !FACES : beq .new : cmp.w #3 : bcc .same
.new
    lda.w !IDS : sta.w !OLDIDS : lda.w !IDS+2 : sta.w !OLDIDS+2
    stz.w !FDONE
    lda.w #3 : sta.w !FACES
.same
    lda.w #!M : sta.w !READY
    plb
    sep #$20
    rts

Record: dw $1000,$10A0,$1140,$11E0
Name:   dw $2542,$25C2,$2642,$26C2                      ; the retranslation's names: column 1
Place:  dw !OV+2*64+4,!OV+2*64+18,!OV+6*64+4,!OV+6*64+18
Last:   dw !OV+5*64+4,!OV+5*64+18,!OV+10*64+4,!OV+10*64+18       ; the line of the AP bar

Panel:                          ; one member: Y = the battle record, !P = 0, 2, 4, 6
    sty.w !REC
    lda.l Last,x : pha
    lda.l Place,x : tax : stx.w !POS
    stz.w $0000,x : stz.w $0002,x : stz.w $0040,x : stz.w $0042,x : stz.w $0080,x : stz.w $0082,x   ; the face shows through
    ; ailments as the game's icons: the first beside HP, the second beside AP
    lda.w $006C,y : bit.w #$0001 : beq + : lda.w #$20F7 : jsr Icon
+   ldy.w !REC : lda.w $006C,y : bit.w #$0004 : beq + : lda.w #$20F5 : jsr Icon
+   ldy.w !REC : lda.w $0045,y : bit.w #$0008 : beq + : lda.w #$20F4 : jsr Icon
+   ldy.w !REC : lda.w $0045,y : bit.w #$0010 : beq + : lda.w #$20F6 : jsr Icon
+   ldx.w !POS : ldy.w !REC
    lda.w $0048,y : jsr Number      ; a zombie ($45 bit $40) keeps its number: the game marks it in the level's place
    ldy.w !REC : lda.w $0071,y : and.w #$007F : sta.w !Q     ; the game's bar, which moves: 0-64
    asl : clc : adc.w !Q : lsr #3 : bne + : lda.w !Q : beq + : lda.w #1
+   sta.w !Q
    lda.w !POS : clc : adc.w #64+4 : tax
    lda.w #$3861 : sta.w !CELL : jsr Bar_draw
    ldy.w !REC : lda.w !POS : clc : adc.w #128 : tax
    lda.w $004C,y : jsr Number
    ldy.w !REC : lda.w $004E,y : sta.w !MAX : lda.w $004C,y : sta.w !CUR
    plx : stz.w $0000,x : stz.w $0002,x
    inx #4 : lda.w #$3461                           ; falls into Bar

Bar:                            ; A = the empty bar's cell, X = where; three cells of !CUR / !MAX
    sta.w !CELL
    stz.w !Q
    lda.w !MAX : beq .draw
    lda.w !CUR : beq .draw
    cmp.w !MAX : bcc +
    lda.w #24 : sta.w !Q : bra .draw
+   ldy.w #5                                        ; CUR * 32 / MAX, without the hardware's divider (the game may be using it)
-   asl : asl.w !Q
    cmp.w !MAX : bcc +
    sbc.w !MAX : inc.w !Q
+   dey : bne -
    lda.w !Q : asl : clc : adc.w !Q : lsr #2 : bne ++ : inc     ; of 24 dots, at least one
++  sta.w !Q
.draw
    ldy.w #3
-   lda.w !Q : cmp.w #8 : bcc +
    lda.w #8
+   pha : clc : adc.w !CELL : sta.w $0000,x : inx #2
    pla : eor.w #$FFFF : sec : adc.w !Q : sta.w !Q
    dey : bne -
    rts

Number:                         ; A = 0-999, into the cells at X+4, in the colour of the member's name
    pha : ldy.w !P : lda.w !HI,y : ora.w #$20A0 : sta.w !DIGIT : pla
    ldy.w #0
-   cmp.w #100 : bcc + : sbc.w #100 : iny : bra -
+   pha : tya : beq + : ora.w !DIGIT : sta.w $0004,x
+   sty.w !Q : pla : ldy.w #0
-   cmp.w #10 : bcc + : sbc.w #10 : iny : bra -
+   ora.w !DIGIT : sta.w $0008,x
    tya : bne + : ldy.w !Q : beq .out
+   ora.w !DIGIT : sta.w $0006,x
.out
    rts

Icon:                           ; A = the cell; the first free of two places
    ldx.w !POS : ldy.w $000A,x : cpy.w #$2003 : bne +
    sta.w $000A,x : rts
+   ldy.w $008A,x : cpy.w #$2003 : bne +
    sta.w $008A,x
+   rts

RightSide:
    lda.w !MENU : beq + : lsr : beq .menu
    lda.w #$2003 : ldx.w #22                        ; the enemy's window stays as it is; nothing of it in line 29
-   sta.w !OV+10*64+30,x : dex #2 : bpl -
    rts
+   ldx.w #6                                        ; everyone acts: the names; the game's levels stay
.who
    lda.l Name,x : tay
    lda.l NameTo,x : phx : tax
    !char = 0
while !char < 4
    lda.w $0000+!char*2,y : and.w #$E3FF : sta.w $0000+!char*2,x
    !char #= !char+1
endwhile
    plx : dex #2 : bpl .who
    rts
.menu                           ; choosing: as the retranslation has it (there is room for the level only); the numbers show whose turn it is
    rts
NameTo: dw !OV+2*64+34,!OV+4*64+34,!OV+6*64+34,!OV+8*64+34

; two faces share a palette: which of the 276 pairs, their tiles, their colours
macro pair(k)
    lda.w !IDS+<k>*2 : and.w #$00FF : sta.w !A1
    lda.w !IDS+<k>*2+1 : and.w #$00FF : sta.w !B1
    lda.w !A1 : cmp.w #$00FF : bne ?a
    ldx.w #0 : lda.w !B1 : bne ?a1 : inx
?a1:
    stx.w !A1
?a:
    lda.w !B1 : cmp.w #$00FF : beq ?b0
    cmp.w !A1 : bne ?b
    eor.w #1 : sta.w !B1 : bra ?b
?b0:
    ldx.w #0 : lda.w !A1 : bne ?b1 : inx
?b1:
    stx.w !B1
?b:
    lda.w !A1 : cmp.w !B1 : bcs ?swap
    sta.w !LO : lda.w !B1 : sta.w !HI1
    ldx.w #32 : ldy.w #224 : bra ?s
?swap:
    sta.w !HI1 : lda.w !B1 : sta.w !LO
    ldx.w #224 : ldy.w #32
?s:
    stx.w !SRC+<k>*8 : sty.w !SRC+<k>*8+4
    lda.w !HI1 : asl : tax : lda.l Triangle,x : clc : adc.w !LO     ; the pair's number
    pha : asl : xba : and.w #$00FF : clc : adc.w #$00F3 : sta.w !SRC+<k>*8+2 : sta.w !SRC+<k>*8+6     ; / 128: the bank
    pla : and.w #$007F : xba : asl : tay
    clc : adc.w !SRC+<k>*8 : sta.w !SRC+<k>*8
    tya : clc : adc.w !SRC+<k>*8+4 : sta.w !SRC+<k>*8+4
    tyx : ldy.w #0
    lda.w !SRC+<k>*8+2 : cmp.w #$00F4 : beq ?ee : bcs ?ef
?ed:
    lda.l $F30002,x : sta.w !PAL+2+<k>*32,y : inx #2 : iny #2 : cpy.w #30 : bne ?ed : bra ?f
?ee:
    lda.l $F40002,x : sta.w !PAL+2+<k>*32,y : inx #2 : iny #2 : cpy.w #30 : bne ?ee : bra ?f
?ef:
    lda.l $F50002,x : sta.w !PAL+2+<k>*32,y : inx #2 : iny #2 : cpy.w #30 : bne ?ef
?f:
    rts
endmacro

Pair0:
    %pair(0)
Pair1:
    %pair(1)
Triangle:                       ; n * (n - 1) / 2
!num = 0
while !num < 24
    dw !num*(!num-1)/2
    !num #= !num+1
endwhile

assert pc() <= $F5FFFF
