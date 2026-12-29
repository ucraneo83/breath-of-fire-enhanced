; Breath of Fire - Enhanced: dash, as in the Game Boy Advance version. Hold B while walking: twice as fast.
; GBA: flag 0x030043CC, set from B when the player's step begins (0x0802C42C), cleared when it ends (0x0802BF36);
; the step's speed is doubled (0x0802C0AA) and the walking picture moves on twice (0x0802D2D8).
; The SNES game already has the doubling at $87:9FF4 (for one of its own cases and for a test switch of the
; developers at $7EFFFA, which is replaced here). Steps that the story makes ($87:9DD3) are not changed.
; With the option on Auto (options.asm) it is the other way round: always dash, B walks (0x0802C45C).

!DASH = $7EFFF8                 ; 1 = this step is a dash

assert read4($8783F6) == $80C62A22, "walking routine differs (picture)"
assert read4($878403) == $811440A9, "walking routine differs (end of a step)"
assert read4($879DFA) == $048982A5, "walking routine differs (begin of a step)"
assert read4($879FE4) == $7EFFFAAF && read4($879FE8) == $C9008229 && read4($879FEC) == $0ED00082 && read4($879FF0) == $0AD083A6, "walking speed differs"

org $8783F6 : jsl WalkPicture           ; was JSL $80C62A
org $878403 : jsl StepDone              ; was LDA #$40 / TRB $81
org $879DFA : jsl StepBegin             ; was LDA $82 / BIT #$04

org $879FE4                             ; A 16-bit; 16 bytes: the test switch
    jsl Dashing : bcs SpeedTwice
    bra SpeedDone
    nop #8
SpeedTwice = $879FF4
SpeedDone = $879FFE

; The companions: their speed has the same doubling at $87:B018 and the same test switch at $87:B009. They begin
; their step up to six frames after the leader and must keep up: scenes wait until everybody has arrived
; (the Wizard's hall in Karma Tower stopped for good when they lagged behind).
assert read4($87B009) == $7EFFFAAF && read4($87B00D) == $82C98229 && read4($87B011) == $83AE13D0 && read4($87B015) == $C20ED010, "companions' speed differs"
assert read4($87AE84) == $80C62A22, "companions' picture differs"

org $87B009                             ; A 8-bit; 15 bytes
    jsl Dashing : bcs FollowTwice
    bra FollowDone
    nop #7
FollowTwice = $87B018
FollowDone = $87B026

org $87AE84 : jsl WalkPicture           ; was JSL $80C62A

org $B79000
; In scenes everybody moves as on the SNES (user's rule): no dash while the story steers ($1082 bit 2).
Dashing:                                ; carry set = dash; any width of A
    php : sep #$20
    lda.l $7E1082 : and.b #$04 : bne .no
    lda.l !DASH : beq .no
    plp : sec : rtl
.no
    plp : clc : rtl

WalkPicture:
    jsl $80C62A
    jsl Dashing : bcc .done
    jsl $80C62A
.done
    rtl

StepDone:
    lda.b #$00 : sta.l !DASH
    lda.b #$40 : trb $81
    rtl

StepBegin:                              ; A 8-bit (its high byte stays 0), D = the walker
    lda.w $0CAB : and.b #$0F : beq .store               ; no direction: no step, no dash
    lda.w $0CAB : and.b #$80 : eor.l $7E500B            ; bit 7 = B; bit 7 of the option = always dash
    asl : lda.b #$00 : rol
.store
    sta.l !DASH
    lda $82 : bit.b #$04                ; the zero flag goes back
    rtl
