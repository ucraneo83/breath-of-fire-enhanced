; Breath of Fire - Enhanced: where the four items of the GBA version are found (on the GBA: only by trading between two
; consoles). Decided with the user on 2026-12-28: rare finds from the strongest monsters of the last areas.
;
; The monster that falls last can leave something (84:C1B9): a chance of the monster's own ($81F38F: 32, 16, 8 or 1 of 256),
; then one of the two things of its pair. That stays as it is. Before it, the monsters in the list below get a small chance
; of their own to leave one of the new items instead.
!FREE_DROPS = $B78100           ; the part of the ROM that we added
!WON        = $0FB4             ; what is left, 0 = nothing; only things, one byte. $F0 to $F3 = our four
!RANDOM     = $80C9C0           ; A = 0-255; keeps X and Y
!TAKE       = $94EA6C           ; puts $0000 = number, $0001 = kind and count into the bag; carry set = full
!KINDS      = $8192F2           ; for every kind: start of its table in bank A7, bytes for each item

assert read4($84C1B9) == $DA0FB49C && read4($84C1BD) == $80C9C022, "what a monster leaves differs"
assert read4($83D50E) == $8D0FB4AD && read4($83D519) == $94EA6C22 && read2($83D51D) == $3AB0, "taking the thing differs"
assert read4($83D530) == $8D0FB4AD && read4($83D53F) == $A00004AE && read4($83D545) == $A7F200BF, "name of the thing differs"
assert read4(!KINDS) == $000EF200 && read4(!KINDS+4) == $0010E200 && read4(!KINDS+8) == $0010E800, "table of kinds differs"

org $84C1B9                     ; 8 bytes: STZ $0FB4 / PHX / JSL $80C9C0
    phx
    jsl RareFind
    nop #3

org $83D50E                     ; 15 bytes: the thing's number and one piece, JSL $94EA6C
    jsl TakeIt
    nop #11
org $83D530                     ; 21 bytes: X = the name's place behind $A7F200, Y = 0
    jsl NameOfIt
    nop #17
org $83D545
    lda.l $A70000,x             ; was $A7F200,X

org !FREE_DROPS                 ; A 8 bits, X/Y 16, D = the monster's record: $0E its number. Returns the random number for the usual find
RareFind:
    stz.w !WON
    phx
    ldx.w #0
.next
    lda.l .list,x : cmp #$FF : beq .usual
    cmp $0E : beq .this
    inx #3 : bra .next
.this
    jsl !RANDOM
    cmp.l .list+1,x : bcs .usual
    lda.l .list+2,x : sta.w !WON
    plx : lda #$FF : rtl        ; above every chance: no usual find
.usual
    plx : jml !RANDOM
.list                           ; monster, chance of 256, item
    db 117,4,$F0                ; Claw      S.Arms
    db  94,4,$F1                ; Golem     S.Armor
    db  26,4,$F2                ; Ruga      S.Shld
    db  88,4,$F3                ; Gargoyle  S.Helm
    db $FF

TakeIt:
    jsr Word : jml !TAKE

NameOfIt:                       ; as the game's own 80:DBE1, which needs another data bank
    jsr Word
    rep #$20 : lda.w $0001 : and.w #$0030 : lsr #2 : tax : sep #$20
    lda.l !KINDS+2,x : sta.w $0002
    jsl $94E87D                 ; $0004 = $0000 * $0002; keeps X
    rep #$20 : lda.l !KINDS,x : clc : adc.w $0004 : tax : sep #$20
    ldy.w #0 : rtl

Word:                           ; $0000 = number, $0001 = kind (upper half) and one piece
    lda.w !WON : sta.w $0000
    cmp #$F0 : bcs .gear
    lda #$01 : sta.w $0001 : rts
.gear
    rep #$20 : and.w #$0003 : asl : tax : lda.l .items,x : sta.w $0000 : sep #$20 : rts
.items
    dw $110F,$2110,$213A,$217D  ; weapon 15, armour 16, 58, 125, as on the GBA (0x0809D4D4)
assert pc() <= $B78200
