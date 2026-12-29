; Breath of Fire II - Enhanced: the six items only the GBA version has.
; Their records (name, price, who may wear it) come from the user's GBA ROM: tools/fan_base_bof2.py.
;   4F Marlin     as the MoonDrop, in the menu and in battle          (GBA 0x0813E7EC, 0x08193170 and 0x0808CA4C, entry 4F)
;   59 E-Bean     the most HP + 30, at most 999                       (GBA 0x08079038)
;   5A M-Bean     the most AP + 30, at most 511                       (GBA 0x08079064)
;   B0 SoulArms, B1 SoulSprd, B2 SoulRobe: only to wear, no code
; On the GBA they come only from trading items between two consoles (table 0x0818F704).
!ITEMS = $C06D17                ; what an item does in the menu: 96 routines, JSR (!ITEMS,X) at C0:6D0E
!NOTHING = $6DD7                ; the routine for "no effect"
!FREE_ITEMS = $C09900           ; where the old window texts were (tools/fan_base_bof2.py empties it)

assert read2(!ITEMS+2*$4F) == !NOTHING && read2(!ITEMS+2*$59) == !NOTHING, "item routines differ"
assert read2(!ITEMS+2*$5A) == !NOTHING && read2(!ITEMS+2*$06) == $6E76, "item routines differ"
assert read1($C0D271+$4F) == 0 && read1($C0D271+$06) == $33, "battle routines differ"
assert read2($C0CA7A+2*$4F) == $57E6 && read2($C0CA7A+2*$06) == $59BB, "battle effects differ"
assert read2($C3B83F) == $B3C9 && read2($C20B3A) == $B3C9, "limit of the weapons differs"
assert read4(!FREE_ITEMS) == 0, "place not free"

org !ITEMS+2*$4F : dw $6E76
org !ITEMS+2*$59 : dw Bean_HP
org !ITEMS+2*$5A : dw Bean_AP
org $C0D271+$4F : db $33        ; in battle: what is seen
org $C0CA7A+2*$4F : dw $59BB    ; in battle: what it does

; weapons are 5C to B1 on the GBA (0x08023342, 0x080238B6), 5C to B2 on the SNES, where B2 is empty: the SoulRobe is armour
org $C3B840 : db $B2            ; the kind a thing gets in the bag
org $C20B3B : db $B2            ; a thing used in battle

org !FREE_ITEMS                 ; in: A 8 bits, X/Y 16, Y = the character (place in $7E5000). Out: carry set = no effect, Y = the message
Bean:
.HP
    tyx : rep #$20
    lda $7E500A,x : cmp.w #999 : bcs .no
    adc.w #30 : cmp.w #1000 : bcc + : lda.w #999
+   sta $7E500A,x : bra .done
.AP
    tyx : rep #$20
    lda $7E500E,x : cmp.w #511 : bcs .no
    adc.w #30 : cmp.w #512 : bcc + : lda.w #511
+   sta $7E500E,x
.done
    sep #$20 : clc : rts
.no
    sep #$20 : ldy.w #$0AAC : sec : rts
assert pc() <= $C09980
