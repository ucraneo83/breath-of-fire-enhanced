; test copy only: the call of RareFind at 84:C1BA goes to a loop over all states of the random number (four numbers taken
; in turn, $D0 = whose turn; each 0-255). For the monster in $70:1F00: hits per item at $70:1000 (16 bits each), wrong
; answers at $70:1200 (a hit must give $FF back, a miss must leave $0FB4 at 0, X and Y must stay), finished = $70:1F02.
lorom
!R = read1($84C1BB)+(read1($84C1BC)<<8)+(read1($84C1BD)<<16)
org !R : RareFind:
org $84C1BA : jsl Loop
org $B7F800
Loop:
    php : sep #$20 : lda.l $701F02 : beq + : plp : jml RareFind
+   rep #$30 : phb : phx : phy
    lda.l $7E00D0 : pha : lda.l $7E00D2 : pha : lda.l $7E00D4 : pha
    sep #$20 : lda $0E : pha : lda.l $7E0FB4 : pha : rep #$30
    ldx.w #$03FE : lda.w #0
-   sta.l $701000,x : dex #2 : bpl -
    ldy.w #0
.all                            ; Y = 0-1023: upper two bits whose turn, lower eight the number
    sep #$20 : tya : sta.l $7E00D1 : sta.l $7E00D2 : sta.l $7E00D3 : sta.l $7E00D4
    rep #$20 : tya : xba : sep #$20 : sta.l $7E00D0
    lda.l $701F00 : sta $0E
    ldx.w #$1234 : phy : phb : lda.b #$84 : pha : plb : jsl RareFind : plb
    sta.l $701F04 : rep #$20 : tya : cmp $01,s : bne .bad : cpx.w #$1234 : bne .bad : sep #$20
    lda.l $7E0FB4 : beq .miss
    lda.l $701F04 : cmp #$FF : bne .bad
    rep #$20 : lda.l $7E0FB4 : and.w #$00FF : asl : tax : lda.l $701000,x : inc : sta.l $701000,x
    bra .miss
.bad
    rep #$20 : lda.l $701200 : inc : sta.l $701200
.miss
    rep #$30 : ply : iny : cpy.w #1024 : bne .all
    lda.w #$0001 : sta.l $701F02
    sep #$20 : pla : sta.l $7E0FB4 : pla : sta $0E
    rep #$30 : pla : sta.l $7E00D4 : pla : sta.l $7E00D2 : pla : sta.l $7E00D0
    ply : plx : plb : plp : jml RareFind
