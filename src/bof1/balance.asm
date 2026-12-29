; Breath of Fire - Enhanced: the Game Boy Advance version's balance.
; Applied with asar to the USA ROM (LoROM, enlarged to 2 MB). The addresses were found by comparing both
; ROMs (tools/survey, docs/GBA-SURVEY.md). The code in this file is new.
;
; The GBA version changes only this. EXP, gold, prices, enemy tables, EXP per level, the payout factors, damage,
; spells, turn order and level-up gains are the same in both games (docs/GBA-SURVEY.md).
;   - battles with a number (bosses, story): enemies have a quarter less HP and defence (GBA 0x08085F10)
;   - battle 61 (Cerl): a hit leaves her at least 1 HP (GBA 0x08080B5E)
;   - P.Bug: poisons in 1 to 4 of 16 turns, not in every one (GBA 0x08152AFC, group 14 of the table of actions)
;   - world map: 12 checks without a battle after the last one, not 8 (GBA 0x08074F72)

!BATTLE = $0F00                 ; number of the battle, 0 = random (GBA 0x03004F50)
!ENEMIES = $1580                ; first enemy record
!CERL = 61

; stop if this is not the ROM we expect
assert read4($8481F4) == $8BA010BF && read4($8481F8) == $0A00FF29, "enemy loader differs (defence)"
assert read4($8481FF) == $8BA009BF && read1($848203) == $99, "enemy loader differs (HP)"
assert read4($83C554) == $4EBD20C2 && read2($83C558) == $4800, "damage code differs"
assert read4($8ADE7C) == $C91090AD && read2($8ADE80) == $9009, "encounter check differs"

; --- enemy loader: A 16-bit, X = record in the monster table, Y = enemy in work RAM ---------------
org $8481F4                     ; 8 bytes: LDA $8BA010,X / AND #$00FF / ASL
    jsl Defence
    nop #4
org $8481FF                     ; 4 bytes: LDA $8BA009,X
    jsl Hp

; --- a hit begins: X = target, $14 = damage --------------------------------------------------------
org $83C554                     ; 5 bytes: REP #$20 / LDA $004E,X
    jsl Hit
    nop

; --- world map: first battle on check 13 (was 9) ---------------------------------------------------
org $8ADE80
    db 13

; --- how often a monster of group 14 (only the P.Bug) uses its special action, of 16; was 16 four times. Bits 4
; and 5 of $0F29 choose one of the four (83:B8D9) ------------------------------------------------------
assert read4($8B9A38) == $10101010, "table of actions differs"
org $8B9A38
    db 1,2,4,2

org $B78000
Defence:
    lda.l $8BA010,x : and.w #$00FF : asl
    bra Cut

Hp:                             ; $FFxx = cannot be hurt; the game looks at the high byte, so leave it whole
    lda.l $8BA009,x
    cmp.w #$FF00 : bcs Cut_done

Cut:                            ; value - value/4 in battles with a number
    pha
    lda.w !BATTLE : and.w #$00FF : beq .random
    lda $01,s : lsr #2
    eor.w #$FFFF : sec : adc $01,s
    sta $01,s
.random
    pla
.done
    rtl

Hit:                            ; returns A 16-bit = HP of the target
    rep #$20
    lda.w !BATTLE : and.w #$00FF : cmp.w #!CERL : bne .done
    cpx.w #!ENEMIES : bcc .done
    lda $14 : cmp.w $004E,x : bcc .done     ; not deadly
    lda.w $004E,x : beq .none
    dec
.none
    sta $14
.done
    lda.w $004E,x
    rtl
assert pc() <= $B78100
