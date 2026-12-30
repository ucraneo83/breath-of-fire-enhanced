; Breath of Fire II - Enhanced: Quick Save, as in the Game Boy Advance version. New code.
; Menu: "Save" above "End" (GBA 0x08077E26). Yes: saves map, place and everything a save file holds, then the title.
; Title: START asks first when there is a Quick Save. Starting from it deletes it; "No" keeps it.
;
; The three save files fill 8,160 of the 8,192 bytes, so the save memory grows to 32 KB; the Quick Save is in the
; second 8 KB ($31:6000). The files stay where they are. At the start the game compares $30:6000 with $31:6000
; (the same memory while it has 8 KB) and never saves again when they differ: that one comparison now
; looks at the first bank only. Its other checks are not changed.

!QS = $316000                   ; +0 sum, +2 signature (8), +10 file number, +11 title choice, +12 the block
!QSDATA = !QS+12
!SIZE = $0AA0                   ; $7E5000-$7E5A9F, as a save file
!WIN = $0EB0                    ; window record used for the questions
!YES = $060C                    ; cells of the two words
!NO = $061C
!MARK = $7E4BCE                 ; $B0F2 = "Save" was chosen. State $10 also ends the shops, with anything in $01 (up to build 12 that
                                ; asked the question after a visit to a shop, in the place of what people say)

assert read1($C0FFD8) == $03 && read4($C01651) == $316000DF, "save memory differs"
assert read2($C021D8) == $2205, "title states differ"
assert read4($C18125) == $21533444 && read4($C18129) == $32464F42 && read4($C1813C) == $6AA06000 && read4($C0395F) == $813CBDAA, "save files differ"
assert read4($C378D2) == $8504690A && read4($C378D6) == $60016400 && read2($C378B5) == $06C9, "menu choice differs"
assert read4($C3A33C) == $C3A488BF && read2($C09878) == $BE36, "figure or menu text differs"
assert read2($C37801) == $0006 && read2($C37885) == $0006 && read2($C38A2C) == $0006, "menu lists differ"
assert read2($C37782) == $0058 && read2($C389D6) == $0058 && read2($C37793) == $0054 && read2($C389E7) == $0054, "menu windows differ"
assert read4($C38A88) == $C51C0FA9 && read4($C38A24) == $118504A9 && read1($C38AB8) == $60, "menu states differ"
assert read1($F53D00) == 0 && read4($F54500) == 0 && read4($C098D8) == 0 && read4($C185A4) == 0 && read4($C185A8) == 0 && read4($C185AC) == 0, "free space is in use"

assert read4($C0470A) == $C3581322 && read4($C3581B) == $7E5054AF && read4($C35827) == $7E5054AF && read4($C35813) == $1000F40B, "party differs"
org $C0470A : jsl Party                 ; was JSL $C35813: the party's records in the order of the line

org $C0FFD8 : db $05                    ; 32 KB
org $C01654 : db $30                    ; compare the first bank with itself

org $C021D8 : dw TitleState             ; state 6 of the title menu
org $C098D8
TitleState:
    jsl TitleQuick
    bcs +                               ; loaded: the loop at $C0219F starts the game
    jmp $2205
+   rts

org $C378D2                             ; ASL / ADC #$04 / STA $00: line number -> menu state
    jsl MenuChoice : rts : nop #3
; $0C86 in the menu: 3 usual, 6 a fishing place (only Items, Equip and End), 7 a hunting ground. A Quick Save made in a hunting ground
; came back as a usual map: black below, no way out (up to build 17). So no Save there either, nor in the area of NoSave.
assert read4($C378A6) == $C90C86AD && read4($C377D0) == $C90C86AD && read4($C378E2) == $C90C86AD, "menu differs"
org $C378A6
    jsl MayChoose : db $B0,$14          ; BCS $C378C0
    lda.b #$12 : jsl $C0A421 : rts
assert pc() <= $C378C0
org $C377D0 : jsl Grey : db $80,$08 : nop #8          ; BRA $C377DE
org $C378E2 : jsl GreyAgain : db $80,$0F : nop #15    ; BRA $C378F7
org $C098D4 : dw $C7C0                  ; text $82
org $C5C7C0 : db $2C : dw $0482 : db "Save",$00
org $C37801 : dw 7                      ; eight lines
org $C37885 : dw 7
org $C38A2C : dw 7

org $C38A88 : jsl SaveState : nop       ; state $10 = End; with our mark set it is ours. Was LDA #$0F / TRB $00C5
org $C38A24 : jsl MenuLine              ; the menu comes back on the line it left. Was LDA #$04 (Swch) / STA $11

org $C09878 : dw $C700                    ; in bank C5
org $C098CA : dw $C780                    ; the grey lines at a fishing or hunting place: "Save" is grey there too
; the text and the two windows of the menu: build/fan_text_bof2.asm (tools/fan_base_bof2.py)
org $C185AC                             ; windows: cell, width, height
Question:   dw $0442 : db 30,10
org $C37782 : dw $85A4-$8440
org $C389D6 : dw $85A4-$8440
org $C37793 : dw $85A8-$8440
org $C389E7 : dw $85A8-$8440
org $C3A33C : jsl FigureY               ; the party's figure in the lower box

org $F53D00
; ---- the block ---------------------------------------------------------------------------------------------------
Signature: db "QSAVBOF2"
FileMark:  db "D4S",$21,"BOF2"            ; as the game writes it, C1:8125

Sum:                                    ; -> A 16-bit = sum of everything after it
    rep #$30
    lda.w #$0000 : tax
-   clc : adc.l !QS+2,x
    inx #2 : cpx.w #!SIZE+10 : bne -
    rts

Valid:                                  ; carry set: there is a good Quick Save
    php : phb : phk : plb
    sep #$20 : rep #$10
    ldx.w #7
-   lda.l !QS+2,x : cmp.w Signature,x : bne .no
    dex : bpl -
    jsr Sum
    cmp.l !QS : bne .no
    sep #$20
    jsr Lost : bcc .yes                 ; made in a hunting ground: good only with a save file to take a place from
    lda.l !QS+10 : jsr File
    ldy.w #0
-   lda.l $300002,x : cmp.w FileMark,y : bne .no        ; the signature of a save file
    inx : iny : cpy.w #8 : bne -
    rep #$20 : lda.l $300032,x : cmp.w #$0260 : beq .no                    ; X is 8 further: its area. 260 = the opening: never saved since New Game
.yes
    plb : plp : sec : rtl
.no
    plb : plp : clc : rtl

Lost:                                   ; carry set: the Quick Save was made in a hunting ground, areas 264-267 (possible up to build 17), or in the
    rep #$20 : lda.l !QSDATA+$3A        ; Uparupa's cave (up to build 18; see NoSave). A 8 bits after it
    cmp.w #$0188 : beq .yes
    cmp.w #$0264 : bcc .no
    cmp.w #$0268 : bcs .no
.yes
    sep #$21 : rts                      ; and carry set
.no
    sep #$20 : clc : rts

File:                                   ; A = file as in $1D75 -> X = its place in $30 (the game's own list, C0:3955)
    rep #$20 : and.w #$00FF : lsr : asl : tax
    lda.l $C1813C,x : tax : sep #$20 : rts

Write:
    php
    jsl $C03A4F                         ; the game's own: map and place into the block
    phb : phk : plb
    sep #$20 : rep #$10
    ldx.w #7
-   lda.w Signature,x : sta.l !QS+2,x
    dex : bpl -
    lda.l $001D75 : sta.l !QS+10
    lda.l $001D77 : and.b #$7F : sta.l !QS+11
    rep #$20
    ldx.w #!SIZE-2
-   lda.l $7E5000,x : sta.l !QSDATA,x
    dex #2 : bpl -
    jsr Sum
    sta.l !QS
    plb : plp
    rtl

Load:                                   ; and delete it
    php : rep #$30
    ldx.w #!SIZE-2
-   lda.l !QSDATA,x : sta.l $7E5000,x
    dex #2 : bpl -
    jsr Lost : bcc .place               ; the party goes on where the save file was made: everything C0:3A4F keeps of the place
    lda.l !QS+10 : jsr File
    rep #$20
    lda.l $30000D,x : sta.l $7E500D
    lda.l $300018,x : sta.l $7E5018
    lda.l $30001A,x : sta.l $7E501A
    lda.l $30001C,x : sta.l $7E501C
    lda.l $30001E,x : sta.l $7E501E
    lda.l $30003A,x : sta.l $7E503A
    lda.l $30003C,x : sta.l $7E503C
    lda.l $30003E,x : sta.l $7E503E
    sep #$20
    lda.l $300017,x : sta.l $7E5017
    lda.l $300039,x : sta.l $7E5039
.place
    rep #$20
    lda.w #$0000 : sta.l !QS : sta.l !QS+2 : sta.l !QS+4
    sep #$20
    lda.l !QS+10 : sta.w $1D75
    lda.b #$00 : sta.l $7EFFFE          ; as after "Game Start"
    rep #$20 : lda.w #$B0F4 : sta.l !MARK : sep #$20                       ; for Party
    lda.l !QS+11 : ora.b #$80 : sta.w $1D77
    plp
    rtl

Party:                                  ; after a Quick Save the one who led leads again (a save file starts with the first of the line). The first
    php : sep #$20 : rep #$10           ; of the line may stand where only the other one can walk: in the woods.
    rep #$20 : lda.l !MARK : cmp.w #$B0F4 : beq .quick
.usual
    plp : jml $C35813
.quick
    lda.w #$0000 : sta.l !MARK
    sep #$20
    lda.b #$03 : pha                    ; $01,s = place, 3-0
.find
    lda $01,s : rep #$20 : and.w #$0003 : tax : sep #$20
    lda.l !QSDATA+$50,x                 ; who walks there
    ldx.w #3
-   cmp.l !QSDATA+$54,x : beq .found
    dex : bpl -
    pla : bra .usual                    ; not the same four: as from a save file
.found
    pha                                 ; $01,s who, $02,s place; X = his place in the line, which is that of his record
    rep #$20 : txa : asl #6 : clc : adc.w #$003F : tax
    lda $02,s : and.w #$0003 : asl #6 : adc.w #$003F : tay
    sep #$20
    phb : lda.b #$7E : pha : plb
-   lda.l !QSDATA+$1E0,x : sta.w $51E0,y
    dex : dey : tya : and.b #$3F : cmp.b #$3F : bne -
    plb
    rep #$20 : lda $02,s : and.w #$0003 : tax : sep #$20
    pla : sta.l $7E5054,x
    pla : dec : pha : bpl .find
    pla
    jsl $C35813
    phx
    ldx.w #$00FF                        ; and the line as it was
-   lda.l !QSDATA+$1E0,x : sta.l $7E51E0,x
    dex : bpl -
    ldx.w #3
-   lda.l !QSDATA+$54,x : sta.l $7E5054,x
    dex : bpl -
    plx : plp : rtl

; ---- questions (the retranslation's font has the colon at ";") ----------------------------------------------------------------
Frame:                                  ; one frame, windows go on (as $C03817)
    lda.b #$01 : jsl $C00E83
    jsl $C06780
    rts

Window:                                 ; an empty window at the bottom, X = text
    phx
    ldx.w #!WIN : ldy.w #$85AC-$8440 : jsl $C06888
    jsr Frame : jsr Frame
    plx
    jsl Text
    inc.w $009B
    rts

Next:                                   ; the same window, empty again, X = text. (Opening it twice would
    phx                                 ; bring the old text back when it closes)
    rep #$20
    ldx.w #$0484                        ; row 18, column 2
.row
    ldy.w #28
.cell
    lda.l $7E067A+$2000 : sta.l $7E2000,x       ; an empty cell of the window
    inx #2 : dey : bne .cell
    txa : clc : adc.w #$0040-56 : tax
    cpx.w #$0684 : bcc .row
    sep #$20
    plx
    jsl Text
    inc.w $009B
    rts

Text:                                   ; $C0974A with the text's address in X, bank EF
    php : phd
    pea.w $0000 : pld
    sep #$20 : rep #$10
    stx $10
    lda.b #$80 : sta $06
    ldy.w #$01A0 : sty $04
    lda.b #bank(TxtSave) : sta $12
    jml $C09776

Close:
    ldx.w #!WIN : jsl $C068B6
    lda.b #$80 : tsb.w $009B
    jsr Frame : jsr Frame : jsr Frame : jsr Frame : jsr Frame
    lda.b #$80 : trb.w $009B
    rts

Wait:                                   ; for A, B or START
    jsr Frame
    lda.w $00DC : and.b #$89 : beq Wait
    lda.b #$02 : jsl $C0A421
    rts

Ask:                                    ; carry set = Yes. Starts on No, as on the GBA
    lda.b #$01 : pha
.show
    lda $01,s
    ldx.w #!YES : ldy.w #3 : jsr Mark   ; A = 0: lit
    lda $01,s : eor.b #$01
    ldx.w #!NO : ldy.w #2 : jsr Mark
    inc.w $009B
.key
    jsr Frame
    lda.w $00DD : and.b #$03 : beq .button
    lda $01,s : eor.b #$01 : sta $01,s
    lda.b #$01 : jsl $C0A421
    bra .show
.button
    lda.w $00DC : bit.b #$08 : bne .no
    bit.b #$81 : beq .key
    lda.b #$02 : jsl $C0A421
    pla : cmp.b #$01                    ; 0 = Yes
    bcs .isno
    sec : rts
.no
    lda.b #$03 : jsl $C0A421
    pla
.isno
    clc : rts

Mark:                                   ; Y cells from X; A = 0: the word is lit
    cmp.b #$00 : beq +
    lda.b #$04
+   eor.b #$04 : sta.w $000A
-   lda.l $7E2001,x : and.b #$E3 : ora.w $000A : sta.l $7E2001,x
    lda.l $7E2041,x : and.b #$E3 : ora.w $000A : sta.l $7E2041,x
    inx #2 : dey : bne -
    rts

; ---- title -------------------------------------------------------------------------------------------------------
TitleQuick:                             ; carry set: a game was loaded
    php : sep #$20 : rep #$10
    jsl Valid : bcc .none
    ldx.w #TxtExists : jsr Window : jsr Wait
    ldx.w #TxtDeletes : jsr Next : jsr Wait
    ldx.w #TxtStart : jsr Next : jsr Ask
    bcc .keep
    jsl Load
    plp : sec : rtl
.keep
    jsr Close
.none
    plp : clc : rtl

; ---- menu --------------------------------------------------------------------------------------------------------
MenuChoice:                             ; A = line; $00 = state = line * 2 + 4, End is $10
    cmp.b #$06 : beq .save
    bcc +
    dec                                 ; End is the eighth line now
+   asl : clc : adc.b #$04 : sta $00
    stz $01
    rtl
.save                                   ; first some frames of the game's own loop: the figure goes away
    lda.b #$F2 : sta.l !MARK : lda.b #$B0 : sta.l !MARK+1
    lda.b #$10 : trb $03
    sta $00
    lda.b #$08 : sta $01
    rtl

NoSave:                                 ; carry set: loading would not bring this place back as it was
    lda.w $0C86 : cmp.b #$07 : beq .no  ; a hunting ground
    phx : ldx.w $0C99
    cpx.w #$0188 : beq .area            ; the cave of the Uparupa: loading puts the trap or a scene's things where the party stands, and no step is
    plx : clc : rts                     ; possible any more (up to build 18)
.area
    plx
.no
    sec : rts

MayChoose:                              ; carry set: the line $11 can be chosen here
    lda.w $0C86 : cmp.b #$06 : beq .fish
    jsr NoSave : bcs .hunt
.yes
    sec : rtl
.fish
    lda $11 : beq .yes
    cmp.b #$02 : beq .yes
    cmp.b #$07 : beq .yes
    clc : rtl
.hunt
    lda $11 : cmp.b #$06 : bne .yes
    clc : rtl

Grey:                                   ; the lines that cannot be chosen, in grey over the menu's text
    lda.w $0C86 : cmp.b #$06 : beq .fish
    jsr NoSave : bcs .hunt
    rtl
.fish
    ldx.w #$0078 : jsl $C0975B : rtl
.hunt
    ldx.w #$0082 : jsl $C0975B : rtl

GreyAgain:                              ; after the cursor has moved
    lda.w $0C86 : cmp.b #$06 : beq + : jsr NoSave : bcs +
    rtl
+   ldx.w #$0026 : jsl $C0975B : bra Grey

MenuLine:
    lda.w $0E7C : sta $11
    rtl

SaveState:
    rep #$20 : lda.l !MARK : cmp.w #$B0F2 : sep #$20 : beq .ours
    lda.b #$0F : trb.w $00C5
    rtl
.ours
    dec $01
    lda $01 : cmp.b #$01 : bne .skip
    lda.b #$00 : sta.l !MARK
    jsl Valid : bcc .free
    ldx.w #TxtOver : bra .ask
.free
    ldx.w #TxtSave
.ask
    lda.w $00C6 : pha : ora.b #$08 : sta.w $00C6     ; the text's layer in front of the faces (the third one stands where the window is)
    jsr Window : jsr Ask
    bcc .back
    jsl Write
    ldx.w #TxtDone : jsr Next : jsr Wait
    jml $C00D54                         ; BootGame, as after the demo. The retranslation shows its flame title only after switching on: file menu
.back
    pla : sta.w $00C6
    lda.b #$0C : sta $00                ; draws the whole menu again ($C389C3)
    lda.b #$04 : sta $01
.skip                                   ; over the rest of the End state, to its RTS
    rep #$20
    lda.w #$8AB7 : sta $01,s
    sep #$20
    rtl

FigureY:
    lda.l $C3A488,x : clc : adc.b #$08
    rtl

TxtSave:
    db $20 : dw $0486
    db "Make",$FF,"a",$FF,"Quick",$FF,"Save",$FF,"now?",$02,$02,$02,$01,$03,"Yes",$01,$05,"No",$00
TxtOver:
    db $20 : dw $0486
    db "Replace",$FF,"the",$FF,"Quick",$FF,"Save",$02,"you",$FF,"made",$FF,"before?",$02,$02,$01,$03,"Yes",$01,$05,"No",$00
TxtDone:
    db $20 : dw $0486
    db "Your",$FF,"Quick",$FF,"Save",$FF,"is",$FF,"ready.",$02,"You",$FF,"may",$FF,"stop",$FF,"here.",$00
TxtExists:
    db $20 : dw $0486
    db "You",$FF,"have",$FF,"a",$FF,"Quick",$FF,"Save",$02,"to",$FF,"go",$FF,"on",$FF,"from.",$00
TxtDeletes:
    db $20 : dw $0486
    db "It",$FF,"works",$FF,"only",$FF,"once;",$02,"going",$FF,"on",$FF,"from",$FF,"it",$02,"erases",$FF,"it.",$00
TxtStart:
    db $20 : dw $0486
    db "Go",$FF,"on",$FF,"from",$FF,"your",$02,"Quick",$FF,"Save?",$02,$02,$01,$03,"Yes",$01,$05,"No",$00
assert pc() <= $F54500
