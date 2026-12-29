; NOTE: adapter/spcfix.py rewrites parts of this code after asar (bsnes savestate fix). Change both together.
; ---------------- faster music / sample upload ----------------
; The game froze 16-110 frames whenever songs or fishing samples went to the sound CPU.
; Command $9A (samples, 9-byte blocks) is replaced by a block copy: up to 255 packets of 3 bytes, every packet still
; acknowledged. Packet i carries bytes i, i+L, i+2L of the block, so the receiver needs one index only.
org $B693E6 : base $0F35
arch spc700
    movw ya,$F5 : movw $E0,ya           ; target
    mov x,$F7 : mov $E6,x : mov $E7,#$00 ; L
    mov $F1,#$37 : mov $F4,$00
    mov a,#$00 : setc : sbc a,$E6 : mov x,a          ; first index = 256-L
    mov $E2,a : mov $E3,#$00
    movw ya,$E0 : subw ya,$E2 : movw $E0,ya
    mov.w SpD0+1,a : mov.w SpD0+2,y
    addw ya,$E6 : mov.w SpD1+1,a : mov.w SpD1+2,y
    addw ya,$E6 : mov.w SpD2+1,a : mov.w SpD2+2,y
    mov a,x : mov y,a
SpW: cmp y,$F4 : bne SpW
    mov a,$F5
SpD0: mov.w $0000+y,a
    mov a,$F6
SpD1: mov.w $0000+y,a
    mov a,$F7 : mov $F4,y
SpD2: mov.w $0000+y,a
    inc y : bne SpW
    inc $00 : mov $F1,#$37 : mov $F4,$00
    jmp $0E7D
SpEnd:
assert pc() <= $0FB0
arch 65816
base off

; A savestate made with an older build still carries the original driver in sound RAM. MAGIC is set right after the new
; driver was loaded at power-on; without it the original transfer code runs unchanged.
!MAGIC = $1EFE
org $B68141
    jsl DrvLoaded
org $B68618
    jsl SmpHead : nop
org $B6865E
    jsl SmpBody : nop : nop
org $B68777
    jsl SeqHook : nop

org $DFA000
!P0 = $00
!P1 = $03
!P2 = $06
!N  = $09
!DS = $0B
!L  = $0D
DrvLoaded:
    lda #$0F : sta $29                  ; original code
    rep #$20 : lda #$5AFE : sta.w !MAGIC : sep #$20
    rtl
SmpHead:                                ; M8
    rep #$20
    lda.w !MAGIC : cmp #$5AFE : beq .new
    sep #$20 : jsr Echo : rep #$20
    rtl
.new
    pla : sep #$20 : pla : rep #$20     ; drop the return address
    lda $06 : inc : inc : pha
    jml $B68642
SmpBody:                                ; M16
    lda.w !MAGIC : cmp #$5AFE : beq .new
    lda $08 : asl : adc $08 : tax
    rtl
.new
    pla : sep #$20 : pla : rep #$20
    jsr SmpSend
    jml $B68698
SeqHook:
    lda.w !MAGIC : cmp #$5AFE : beq .new
    ldy #$0003 : lda [$0A],y
    rtl
.new
    pla : sep #$20 : pla : rep #$20
    jsr SeqSend
    jml $B687FA                         ; rts
Echo:                                   ; wait until the last command was taken (B6:8823)
    lda.w $1FE0 : inc.w $1FE0
-   cmp.w $2140 : bne -
    rts
SmpSend:                                ; Y = source, $0C = bank, target $06+2, $08 blocks of 9 bytes
    lda $08 : asl : asl : asl : clc : adc $08 : pha
    lda $06 : inc : inc : tax
    pla
    jmp Send3b
SeqSend:                                ; [$0A] = address(3), length(2); X = target; returns A = length
    ldy #$0003 : lda [$0A],y : sta $08
    ldy #$0002 : lda [$0A],y : pha
    lda [$0A] : tay
    pla : sta $0C : stz $0A
    lda $08
    jsr Send3b
    lda $08
    rts
; A = bytes, X = target, Y = source address, $0C = source bank. M/X 16 bit in and out
Send3b:
    phd
    pha : phx : pha                     ; L (free), target, bytes
    tsc : sec : sbc.w #6 : tcs          ; P1, P2
    sep #$20 : lda $0C : pha : rep #$20 : phy   ; P0
    tsc : inc : tcd
.chunk
    ; bytes that lie in this bank
    lda #$0000 : sec : sbc !P0 : cmp !N : bcc + : lda !N : +
    cmp.w #765 : bcc .small
    lda.w #255 : bra .len
.small
    ldx #$0000
-   sec : sbc.w #3 : bcc + : inx : bra - : +
    txa : bne .len
    lda !N : cmp.w #3 : bcs + : jmp .rest : +
    lda.w #1
.len
    sta !L
    lda !P0 : ldx !P0+2 : jsr .add : sta !P1 : stx !P1+2
    jsr .add : sep #$20 : pha : txa : sta !P2+2 : pla : rep #$20 : sta !P2
    ; header
    sep #$20
    jsr Echo
    lda !DS : sta.w $2141 : lda !DS+1 : sta.w $2142 : lda !L : sta.w $2143
    lda #$9A : sta.w $2140
    jsr Echo
    rep #$20
    ; pointers relative to the first index 256-L
    lda.w #256 : sec : sbc !L : tay
    pha
    lda !P0 : sec : sbc $01,s : sta !P0
    lda !P1 : sec : sbc $01,s : sta !P1
    lda !P2 : sec : sbc $01,s : sta !P2
    pla
    sep #$30
    ; the port still shows the header's acknowledge number. If that equals the first index, the first packet cannot be
    ; seen as taken: give the receiver a fixed time (330 us, it needs 140) instead
    tya : inc : cmp.w $1FE0 : bne +
    lda [!P0],y : sta.w $2141 : lda [!P1],y : sta.w $2142 : lda [!P2],y : sta.w $2143 : sty.w $2140
    ldx.b #200
-   dex : bne -
    iny : beq .last
+
    lda [!P2],y : xba : lda [!P0],y : tax : lda [!P1],y
.pk stx.w $2141 : sta.w $2142 : xba : sta.w $2143 : sty.w $2140
    iny : beq .last
    lda [!P2],y : xba : lda [!P0],y : tax : lda [!P1],y
    dey
-   cpy.w $2140 : bne -
    iny : bra .pk
.last
    ; last packet: its number ($FF) is visible for 25 us only, then the receiver shows the block's acknowledge number.
    ; An NMI can hide the first one, so take either
-   lda.w $2140 : cmp #$FF : beq + : cmp.w $1FE0 : bne - : +
    ldx.b #60                           ; let the receiver clear its ports before the next command
-   dex : bne -
    rep #$30
    ; advance
    lda !L : asl : clc : adc !L : pha
    clc : adc !DS : sta !DS
    lda !N : sec : sbc $01,s : sta !N
    pla
    lda.w #256 : sec : sbc !L : clc : adc !P2 : sta !P2      ; P2 = start of the third part again
    ldx !P2+2 : lda !P2 : jsr .add : sta !P0 : sep #$20 : txa : sta !P0+2 : rep #$20
    lda !N : beq .done : jmp .chunk
.rest
    lda !N : beq .done
    sep #$20
    jsr Echo : lda !DS : sta.w $2141 : lda !DS+1 : sta.w $2142 : lda #$9B : sta.w $2140
    jsr Echo : lda !N : sta.w $2141 : stz.w $2142 : lda #$9B : sta.w $2140
    jsr Echo
    lda [!P0] : sta.w $2141
    dec !N : beq +
    rep #$20 : inc !P0 : bne ++ : lda #$8000 : sta !P0 : inc !P0+2 : ++ : sep #$20
    lda [!P0] : sta.w $2142
+   lda #$9B : sta.w $2140
    rep #$20
.done
    tsc : clc : adc.w #15 : tcs
    pld
    rts
.add                                    ; A/X (address/bank) + L
    clc : adc !L : bcc + : inx : ora #$8000 : +
    rts
print "sound code end ",pc
