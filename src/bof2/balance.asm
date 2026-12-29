; Breath of Fire II - Enhanced: the Game Boy Advance version's balance.
; Applied with asar to the clean USA ROM (HiROM). Addresses were found with
; rages4calm/BreathOfFire2-Disassembly; the values were read from the GBA ROM
; (docs/GBA-SURVEY.md). The code in this file is new.
hirom

!FREE = $F5B000

; stop if this is not the ROM we expect
assert read4($C0E1C2) == $C59014BF, "enemy loader differs"
assert read2($C3275D) == $00AD, "encounter check differs"
assert read2($C3276D) == $05C9, "encounter check differs"
assert read4($C32798) == $C064A622, "encounter chance call differs"
assert read4(!FREE) == 0, "free space is in use"
assert read2($C5A714) == 12000 && read2($C5A734) == 12000 && read2($C5A754) == 12000, "enemy table differs"

; --- rewards: EXP x2, zenny x3 (GBA 0x08025AE4 / 0x08025AEA) -----------------
org $C0E1C2                     ; A 16-bit, X = enemy record; 12 bytes
    jsl Rewards
    nop #8

; --- three enemies: 12000 EXP -> 120 -----------------------------------------
org $C5A714 : dw 120            ; M-Mummy
org $C5A734 : dw 120            ; Widow
org $C5A754 : dw 120            ; Ifeleet

; --- a rare fight on the way in the areas $97 $98 $9A $9B (two Ganets, a DPaladin): 3 of 64, was 4 (GBA 0x0803BA34) ----
assert read4($C48F04) == $A62204A9 && read2($C48F0C) == $1EA9 && read3($C48F0E) == $02DDA2, "rare fight differs"
org $C48F05 : db 3

; --- encounters (GBA 0x0800F428) ----------------------------------------------
; $1C = checks since the last battle, $0000 = $1C / 8, Y = row + $0000
Forced  = $C327A0               ; labels: asar takes a plain number after a branch as the distance itself
Items   = $C32773
org $C3275D                     ; 22 bytes up to $C32773
    jsl Chance
    bcs Forced                 ; an encounter is forced
    bra Items                 ; A = chance; the two items that change it follow
    padbyte $EA : pad $C32773

org $C32798                     ; was JSL $C064A6 (random test)
    jsl HalfChance

org !FREE
Rewards:
    lda.l $C59014,x : asl : sta $56
    lda.l $C59016,x : sta $58 : asl : clc : adc $58 : sta $58
    rtl

Chance:                         ; 8-bit A, 16-bit X/Y
    lda $1C : cmp.b #13 : bcc .safe       ; 12 safe checks (SNES: 4)
    lda $0000 : cmp.b #9 : bcs .done      ; forced from check 72 (SNES: 64); carry set
    phx : tyx : lda.l ChanceTable,x : plx
    clc : rtl
.safe
    lda.b #$00 : clc
.done
    rtl

HalfChance:
    lsr
    jml $C064A6

ChanceTable:                    ; the game's own table $C19DE6, from the user's ROM, and the one byte the GBA reads after its table
!i = 0
while !i < 32
    db read1($C19DE6+!i)
    !i #= !i+1
endwhile
    db $50
assert pc() <= $F5B100
