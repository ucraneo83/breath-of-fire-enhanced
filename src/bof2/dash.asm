; Breath of Fire II - Enhanced: dash, as in the Game Boy Advance version. Hold B while walking: twice as fast.
; Addresses found with rages4calm/BreathOfFire2-Disassembly and by comparing with the GBA ROM; new code.
; Both games choose a step's speed from bits 0-2 of the walker's $1E (table $C19DC4: 0 = normal, 2 = half,
; 4 = double). The GBA adds 4 when B is held as the player's step begins (0x0801225C), and half + 4 is normal
; (0x0800F66A). B does nothing else on the SNES field.
; Ours sets it when the step is certain and puts the old value back when it ends, so that a scene that the
; step starts, or one that starts while the hero pushes against a wall, keeps its own speed.
; With the option on Auto (options.asm) it is the other way round: always dash, B walks (0x0801228A).

!DASH2 = $7EFFE5                ; bit 7 = this step is a dash, bits 0-2 = the speed code before it
                                ; (not $7EFFF0-$7EFFF7: the game keeps its mark "INITOK!!" there)

assert read4($C31376) == $ADEB00A9 && read2($C3137A) == $0CB1, "begin of a step differs"
assert read4($C313F6) == $1F140FA9, "end of a step differs"

; the retranslation runs with B by a routine of its own (C3:FEE9): the original's speed routine is called again, ours decides
assert read3($C31385) == $FEE920, "the retranslation's run differs"
org $C31385 : jsr $28DF
org $C31376 : jsl DashBegin : nop #2    ; was LDA #$00 / XBA / LDA $0CB1
org $C313F6 : jsl DashEnd               ; was LDA #$0F / TRB $1F

org $F53800
DashBegin:                      ; A 8-bit, D = $12C0; the step is certain
    lda.b #$00 : sta.l !DASH2
    lda.w $0CB0 : and.b #$08 : beq .option      ; $0CB0 = buttons held, 8 = B
    lda.b #$80
.option
    eor.l $7E500B : bpl .walk                   ; bit 7 of the option = always dash, B walks
    lda $1E : and.b #$07 : cmp.b #$04 : bcs .walk       ; the game itself is fast already
    ora.b #$80 : sta.l !DASH2
    lda $1E : and.b #$F8
    pha
    lda.l !DASH2 : and.b #$07 : beq .normal
    pla : bra .set              ; half speed: normal now
.normal
    pla : ora.b #$04            ; normal speed: double now
.set
    sta $1E
.walk
    lda.b #$00 : xba : lda.w $0CB1
    rtl

DashEnd:
    lda.b #$0F : trb $1F
    lda.l !DASH2 : bpl .done
    and.b #$07 : pha
    lda $1E : and.b #$F8 : ora $01,s : sta $1E
    pla
    lda.b #$00 : sta.l !DASH2
.done
    rtl
assert pc() <= $F53880

; The second place (GBA 0x08011D00): flying over the world map. A step there has a speed of its own, 1 dot for 16
; frames; the GBA makes it 2 dots for 8 frames and lets the map follow twice as fast ($0E60 = 1).
; Only the pad gets here (C3:2498 reads it), so a flight that a scene steers keeps the SNES speed.
assert read4($C32438) == $A20E609C && read2($C3243C) == $0100, "begin of a step in the air differs"
org $C32438 : jsl FlyStep : nop #2      ; was STZ $0E60 / LDX #$0100

pushpc
org $F53880
FlyStep:                        ; A 8-bit, X 16-bit, D = $12C0; out: X = dots per frame
    stz $0E60
    ldx.w #$0100
    lda.w $0CB0 : and.b #$08 : beq .option
    lda.b #$80
.option
    eor.l $7E500B : bpl .done                   ; as above: bit 7 = always dash, B flies slowly
    lda.b #$07 : sta $2B : sta $2D
    lda.b #$01 : sta $0E60
    ldx.w #$0200
.done
    rtl
assert pc() <= $F53900
pullpc
