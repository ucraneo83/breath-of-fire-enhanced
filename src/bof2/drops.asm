; Breath of Fire II - Enhanced: where the six items of the GBA version are found (on the GBA: only by trading between two
; consoles). Decided with the user on 2026-12-27: rare finds from late monsters, the Marlin in a shop.
;
; The game chooses what a monster carries when it is loaded (C0:E212): a chance of the monster's own ($C092A5: 39 to 255
; of 256), then one of two things, the second in one case of four. That stays as it is. After it, the monsters in the
; list below get a small chance of their own to carry one of the new things instead.
!FREE_DROPS = $F5B100
!SHOPS      = $C3FA60           ; 48 places of lists, counted from here
!FISHSHOP   = !SHOPS+$7B         ; shop 11's list, which is the same as shop 8's: they share that one now

assert read4($C0E237) == $50A610E2, "monster loader differs"            ; SEP #$10 / LDX $50
assert read2(!SHOPS+2*43) == $00AA && read4(!SHOPS+$AA) == $28252423, "fish shop differs"
assert read4(!FREE_DROPS) == 0, "place not free"
assert read2(!SHOPS+2*8) == $0072 && read2(!SHOPS+2*11) == $007B && read4(!SHOPS+$72) == read4(!SHOPS+$7B) && read4(!SHOPS+$76) == read4(!SHOPS+$7F) && read1(!SHOPS+$7A) == 0 && read1(!SHOPS+$83) == 0, "lists of shops differ"

org $C0E237 : jsl RareFind

org !FREE_DROPS                 ; A 8 bits, X/Y 16, D = the monster's record: $0E its number, $5B what it carries
RareFind:
    ldx.w #0
.next
    lda.l .list,x : cmp #$FF : beq .end
    cmp $0E : bne .no
    jsl $C0648B                 ; a random number 0-255; keeps X
    cmp.l .list+1,x : bcs .no
    lda.l .list+2,x : sta $5B : bra .end
.no
    inx #3 : bra .next
.end
    sep #$10 : ldx $50 : rtl    ; what stood at C0:E237
.list                           ; monster, chance of 256, item
    db  51,8,$5A                ; Magicmas  M-Bean
    db  93,8,$59                ; DPaladin  E-Bean
    db 115,8,$5A                ; Carm      M-Bean
    db 114,8,$59                ; Headhutr  E-Bean
    db 111,4,$B0, 111,4,$B2     ; E-Dragon  SoulArms, SoulRobe
    db  22,4,$B1,  22,4,$B2     ; Kimaira   SoulSprd, SoulRobe
    db $FF
assert pc() <= $F5B200

org !SHOPS+2*11 : dw $0072
org !SHOPS+2*43 : dw !FISHSHOP-!SHOPS                   ; the fish shop of a resident of TownShip (records C7:894A, 8C6D, 8EC8), the only one of its kind
org !FISHSHOP : db $23,$24,$25,$28,$26,$27,$4F,0        ; its six fish and the Marlin
