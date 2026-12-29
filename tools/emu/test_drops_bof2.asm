; test copy only: the call of RareFind at C0:E237 goes to a loop over all 65,536 states of the random number ($D6).
; Counts per item in save memory $33:7000 (16 bits each), the monster asked for in $33:7F00, finished = $33:7F02.
hirom
org read1($C0E238)+(read1($C0E239)<<8)+$C00000 : RareFind:
org $C0E237 : jsl Loop
org $E5FD00
Loop:
    php : sep #$20 : lda.l $337F02 : beq + : plp : jsl RareFind : rtl      ; once only: the battle loads two monsters
+   rep #$30 : phb : phx : phy
    lda.l $7E00D6 : pha
    sep #$20 : lda $0E : pha : lda $5B : pha : lda $50 : pha
    lda.b #$33 : pha : plb : rep #$30
    ldx.w #$01FE
-   stz.w $7000,x : dex #2 : bpl -
    ldy.w #0
.all
    tya : sta.l $7E00D6
    sep #$20 : lda.w $7F00 : sta $0E : stz $5B
    phy : jsl RareFind : rep #$30 : ply
    lda $5B : and.w #$00FF : asl : tax : inc.w $7000,x
    iny : bne .all
    lda.w #$0001 : sta.w $7F02
    sep #$20 : pla : sta $50 : pla : sta $5B : pla : sta $0E
    rep #$30 : pla : sta.l $7E00D6
    ply : plx : plb : plp
    sep #$10 : ldx $50 : rtl
