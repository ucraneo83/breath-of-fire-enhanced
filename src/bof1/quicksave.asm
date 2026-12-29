; Breath of Fire - Enhanced: Quick Save, as in the Game Boy Advance version. New code.
; Menu: a ninth icon "SAVE" before END. Yes: saves everything a save file holds and the place, then the title.
; Title: START asks first when there is a Quick Save. Starting from it deletes it; "No" keeps it.
;
; The three save files and their second copies fill 7,680 of the 8,192 bytes, so the save memory grows to 32 KB;
; the Quick Save is at $70:2000. The files stay where they are.
; The game has a "save anywhere" of its developers ($80:FB31): it collects the party and the place, with a mark in
; the map number that makes loading leave the hero where he stood. It is used here with another target.

!QS = $702000                   ; +0 sum, +2 signature (8), +10 file number, +11 free, +12 the block
!QSDATA = !QS+12
!SIZE = $0500                   ; $7E5000-$7E54FF, as a save file
!QFLAG = $7EFFF8                ; $80 = the next save goes to the Quick Save. The dash's byte (0 or 1 there); the game sets it
                                ; to 0 at the start. $7EFFF0-$7EFFF7 hold a mark of the game, "INITOK!!"
!SLOT = $7EFFFC                 ; number of the file being played
!WIN = $0EB8                    ; window record used for the questions
!ICON = $03A0                   ; free tiles for the icon: $3A0, $3A1, $3B0, $3B1
!YES = $060C                    ; cells of the two words, the pointer is one cell before
!NO = $061C

assert read1($80FFD8) == $03 && read4($80802C) == $7EFFF98F && read1($808030) == $9C, "save memory or start differs"
assert read4($80FC45) == $7EFFFCAF && read1($80FC5A) == $2B && read4($80E508) == $008D02A9 && read4($80E502) == $008D02A9, "save or title code differs"
assert read1($81930D) == $07 && read2($819509) == $0086 && read2($81933D) == $0028, "icon row differs"
assert read4($87B298) == $0C2000A9 && read4($87D23B) == $85FC3EBD && read2($87B1C4) == 0, "menu code differs"
assert read4($81FF7A) == 0 && read4($81FF88) == 0 && read4($81FF98) == 0, "free space is in use"

org $80FFD8 : db $05                    ; 32 KB
org $80FC45 : jsl Target                ; was LDA !SLOT
org $80E502 : jsl TitleQuick : nop : rts    ; both were LDA #$02 / STA $0100: the title menu begins
org $80E508 : jsl TitleQuick : nop : rts

org $81930D : db 8                      ; nine icons
org $819509 : dw $0084                  ; one cell further left
org $81933D : dw IconList-$9325-2
org $81FF7A
RowWindow:  dw $00DE : db $0E,$02,0,0   ; middle, half width, half height
Question:   dw $055E : db $0E,$04,0,0
IconList:   dw $2A20,$2A00,$2A2E,$2A08,$2A24,$2A06,$2A26,$2800|!ICON,$2A28

org $87B1C4 : dw $BF20                  ; the menu's state 4 is not used by the game
org $87BF20 : jsl SaveState : rts       ; left over from the row change in options.asm
org $87B298 : jsl RowOpen : nop         ; was LDA #$00 / JSR $DD0C
org $87D23B : jsl NextState : nop       ; was LDA $FC3E,X / STA $02

org $B7C000
; ---- the block ---------------------------------------------------------------------------------------------------
QSignature: db "QSAVBOF1"

QSum:                                   ; -> A 16-bit
    rep #$30
    lda.w #$0000 : tax
-   clc : adc.l !QS+2,x
    inx #2 : cpx.w #!SIZE+10 : bne -
    rts

QValid:                                 ; carry set: there is a good Quick Save
    php
    sep #$20 : rep #$10
    ldx.w #7
-   lda.l !QS+2,x : cmp.l QSignature,x : bne .no
    dex : bpl -
    jsr QSum
    cmp.l !QS : bne .no
    plp : sec : rtl
.no
    plp : clc : rtl

Target:                                 ; A 8-bit; the end of the game's save routine
    lda.l !QFLAG : cmp.b #$80 : beq .quick
    lda.l !SLOT
    rtl
.quick
    lda.b #$00 : sta.l !QFLAG
    phx
    ldx.w #7
-   lda.l QSignature,x : sta.l !QS+2,x
    dex : bpl -
    lda.l !SLOT : sta.l !QS+10
    lda.b #$00 : sta.l !QS+11
    rep #$20
    ldx.w #!SIZE-2
-   lda.l $7E5000,x : sta.l !QSDATA,x
    dex #2 : bpl -
    jsr QSum
    sta.l !QS
    sep #$20
    plx
    rep #$20
    lda.w #$FC59 : sta $01,s            ; go on at $80:FC5A: PLD / RTL, no file is written
    sep #$20
    rtl

QLoad:                                  ; and delete it
    php : rep #$30
    ldx.w #!SIZE-2
-   lda.l !QSDATA,x : sta.l $7E5000,x
    dex #2 : bpl -
    lda.w #$0000 : sta.l !QS : sta.l !QS+2 : sta.l !QS+4
    sep #$20
    lda.l !QS+10 : sta.l !SLOT : sta.w $0113
    plp
    rtl

; ---- questions ---------------------------------------------------------------------------------------------------
QFrame:                                 ; one frame, the screen buffer is shown
    lda.b #$01 : sta.w $00A5
    jsl $80815C
    jsl $94E9D3                         ; the pad ($0CA8-$0CAB), as the menu's own loop $87:DD2E
    jsl $80AD89                         ; the windows
    rts

QWindow:                                ; opens the window, X = text
    phx
    ldx.w #!WIN : ldy.w #Question-$8E9D : jsl $80AE38
-   jsr QFrame                          ; it opens first, it would wipe the text (as $80:F0DB)
    lda.w !WIN+1 : bne -
    plx
    jsl QText
    jsr QFrame
    rts

QNext:                                  ; the open window with another text
    phx
    rep #$20
    ldx.w #$0484                        ; row 18, column 2
.row
    ldy.w #28
.cell
    lda.l $7E267A : sta.l $7E2000,x     ; an empty cell of the window
    inx #2 : dey : bne .cell
    txa : clc : adc.w #$0040-56 : tax
    cpx.w #$0684 : bcc .row
    sep #$20
    plx
    jsl QText
    jsr QFrame
    rts

QText:                                  ; $80:BD80 with the text's address in X, this bank
    php : phd
    rep #$30
    stx.w $0010
    sep #$20
    lda.b #bank(TxtQSave) : sta.w $0012
    rep #$20
    ldx.w #$0024 : txy
    jml $80BDD7

QClose:
    ldx.w #!WIN : jsl $80AE88
-   jsr QFrame
    lda.w !WIN+1 : bne -
    rts

QWait:                                  ; for A, B or START; $0CA9 = changed, $0CAB = held
    jsr QFrame
    lda.w $0CA9 : and.w $0CAB : and.b #$D0 : beq QWait     ; $40 = choose, $80 = cancel (the player's buttons)
    lda.b #$02 : jsl $94EA24
    rts

QAsk:                                   ; carry set = Yes. Starts on No, as on the GBA
    lda.b #$01 : pha
.show
    lda $01,s
    ldx.w #!YES : ldy.w #3 : jsr QMark
    lda $01,s : eor.b #$01
    ldx.w #!NO : ldy.w #2 : jsr QMark
    ldx.w #!YES-2 : jsl $80D7E7
    ldx.w #!NO-2 : jsl $80D7E7
    ldx.w #!YES-2
    lda $01,s : beq +
    ldx.w #!NO-2
+   jsl $80D7D4                         ; the pointer
.key
    jsr QFrame
    lda.w $0CA9 : and.w $0CAB : bit.b #$03 : beq .button
    lda $01,s : eor.b #$01 : sta $01,s
    lda.b #$01 : jsl $94EA24
    bra .show
.button
    bit.b #$80 : bne .no
    bit.b #$40 : beq .key
    lda.b #$02 : jsl $94EA24
    pla : cmp.b #$01
    bcs .isno
    sec : rts
.no
    lda.b #$03 : jsl $94EA24
    pla
.isno
    clc : rts

QMark:                                  ; Y cells from X: A = 0 white, else grey
    cmp.b #$00 : beq +
    lda.b #$1C
+   pha
-   lda.l $7E2001,x : and.b #$E3 : ora $01,s : sta.l $7E2001,x
    lda.l $7E2041,x : and.b #$E3 : ora $01,s : sta.l $7E2041,x
    inx #2 : dey : bne -
    pla
    rts

; ---- title -------------------------------------------------------------------------------------------------------
TitleQuick:
    lda.b #$02 : sta.w $0100            ; what stood there: the menu comes next
    jsl QValid : bcc .none
    ldx.w #TxtQExists : jsr QWindow : jsr QWait
    ldx.w #TxtQDeletes : jsr QNext : jsr QWait
    ldx.w #TxtQStart : jsr QNext : jsr QAsk
    bcc .keep
    jsl QLoad
    jsl $94E9E4                         ; as $80:F2A9 after "Game Start"
    lda.b #$00 : jsl $808D2A
    jsl $808C73
    lda.b #$02 : jsl $80815C
    lda.b #$00 : xba : lda.b #$0A
    jml $8081D8
.keep
    jsr QClose
.none
    rtl

; ---- menu --------------------------------------------------------------------------------------------------------
NextState:                              ; $04 = icon, $02 = this state; X = place in the game's list
    lda $02 : cmp.b #$12 : bne .game
    lda $04 : cmp.b #$07 : bcc .game
    beq .save
    lda.b #$26 : bra .set               ; END
.save
    lda.b #$04 : bra .set
.game
    lda.w $FC3E,x
.set
    sta $02
    rtl

RowOpen:                                ; the window of the row, one cell wider on both sides
    jsr IconTiles
    ldx.w #RowWindow-$8E9D : jsl $80AF2D
    rtl

IconTiles:                              ; four tiles, each inside the time in which no picture is drawn
    ldx.w #0
.tile
    lda.w $4212 : bmi .tile             ; the next one from its beginning; the game's own work comes first
-   lda.w $4212 : bpl -
    phx
    lda.b #$80 : sta.w $2115
    rep #$20
    txa : lsr #4 : tay                  ; 0, 2, 4, 6
    lda.w #!ICON*16
    cpy.w #2 : bcc +
    lda.w #!ICON*16+16
    cpy.w #4 : bcc +
    lda.w #!ICON*16+$100
    cpy.w #6 : bcc +
    lda.w #!ICON*16+$110
+   sta.w $2116
    ldy.w #16
-   lda.l IconData,x : sta.w $2118
    inx #2 : dey : bne -
    sep #$20
    lda.w $4212 : bmi .good
    plx : bra .tile                     ; too late: once more
.good
    pla : pla
    cpx.w #128 : bcc .tile
    rts

SaveState:                              ; the menu's state 4
    jsl QValid : bcc .free
    ldx.w #TxtQOver : bra .ask
.free
    ldx.w #TxtQSave
.ask
    jsr QWindow : jsr QAsk
    bcc .back
    lda.b #$80 : sta.l !QFLAG
    jsl $80FB31
    ldx.w #TxtQDone : jsr QNext : jsr QWait
    lda.b #$00 : jsl $94EA48
    lda.b #$00 : jsl $808D2A
    sei                                 ; the game's start after switching on ($80:8012), but not its line that
    rep #$20                            ; clears $7EFFF9: 1 = the sound program is loaded and runs
    lda.w #$0000 : tcd
    sep #$20
    stz.w $420C : stz.w $420B
    lda.b #$01 : sta.w $4200
    lda.b #$8F : sta.w $2100
    lda.b #$01 : sta.w $420D
    jml $808030
.back
    ldx.w #!WIN : jsl $80AE88
    lda.b #$12 : sta $02                ; the row again, on the same icon
    lda.b #$01 : sta $05
    stz $03
    clc
    rtl

incsrc "../../build/saveicon_bof1.asm"
incsrc "../../build/quicktext_bof1.asm"
assert pc() <= $B7D000
