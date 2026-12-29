; ---------------- fast loading ----------------
; 80:91A5 (LZ -> WRAM) and 80:92C6 (LZ -> VRAM) spent ~1 s per room change unpacking.
;  * blocks listed in KeyLo/KeyBk exist unpacked in banks C9-DE: one DMA instead of the unpacker
;  * every other block goes through a rewritten unpacker (same format, same memory state afterwards)
; DMA channel 1 is unused by the game (0 = general, 5-7 = HDMA), so the NMI cannot disturb a transfer.
org $8091A5 : jsl LzRam : rts
org $8092C6 : jsl LzVram : rts

org $DF8000
KeyLo: incbin "../tmp/lz_lo.bin"     ; packed address, word
KeyBk: incbin "../tmp/lz_bk.bin"     ; packed bank
RawLo: incbin "../tmp/lz_rlo.bin"    ; unpacked copy
RawBk: incbin "../tmp/lz_rbk.bin"
RawN:  incbin "../tmp/lz_n.bin"      ; size
EndLo: incbin "../tmp/lz_elo.bin"    ; first byte behind the packed block (callers may go on reading there)
EndBk: incbin "../tmp/lz_ebk.bin"
!KN = (KeyBk-KeyLo)

Find:                                 ; $3E/$40 -> C=1, X=index*2
    ldx.w #!KN-2
    lda $3E
.l  cmp.l KeyLo,x : beq .q
.n  dex : dex : bpl .l
    clc : rts
.q  lda.l KeyBk,x : eor $40 : and #$00FF : beq .y
    lda $3E : bra .n
.y  sec : rts

; $4A/$4C = source, A = byte offset -> source moved forward (LoROM banks)
Skip:
    clc : adc $4A : bcs .c : bmi .r     ; $8000+x stays below $10000
.c  pha
    and #$8000 : beq .one
    ; crossed twice (offset >= $8000)
    inc $4C
.one inc $4C
    pla : ora #$8000
.r  sta $4A
    rts

; unpacked copy -> B bus: $4A/$4C source, $50 bytes, $4300 mode/target already set for channel 1
Send:
.l  lda #$0000 : sec : sbc $4A          ; bytes left in this bank
    cmp $50 : bcc + : lda $50 : +
    sta.w $4315 : sta $54
    lda $4A : sta.w $4312
    sep #$20
    lda $4C : sta.w $4314
    lda #$02 : sta.w $420B
    rep #$20
    lda #$8000 : sta $4A : inc $4C
    lda $50 : sec : sbc $54 : sta $50 : bne .l
    rts

LzRam:
    rep #$30
    jsr Find : bcs .raw : jmp FastRam
.raw
    phb : pea $8080 : plb : plb
    phx
    lda.l RawLo,x : sta $4A : lda.l RawBk,x : sta $4C
    lda.l RawN,x : sta $46 : sta $50
    lda.w $023A : and #$0080 : beq .cpu    ; picture on: HDMA may run, let the CPU copy
    lda $42 : sta.w $2181
    lda #$8000 : sta.w $4310               ; mode 0 -> $2180
    sep #$20 : lda $44 : and #$01 : sta.w $2183 : rep #$20
    jsr Send
    bra .end
.cpu
    lda $46 : and #$FFF8 : sta $54
    ldy #$0000
-   lda [$4A],y : sta [$42],y : iny : iny
    lda [$4A],y : sta [$42],y : iny : iny
    lda [$4A],y : sta [$42],y : iny : iny
    lda [$4A],y : sta [$42],y : iny : iny
    cpy $54 : bcc -
    sep #$20
-   cpy $46 : bcs + : lda [$4A],y : sta [$42],y : iny : bra - : +
    rep #$20
.end
    plx
    lda.l EndLo,x : sta $3E : lda.l EndBk,x : sta $40
    ldy $46
    plb
    rtl

LzVram:
    rep #$30
    jsr Find : bcs .raw : jmp FastVram
.raw
    phb : pea $8080 : plb : plb
    phx
    sep #$20 : lda #$80 : sta.w $2115 : rep #$20
    lda $42 : sta.w $2116
    lda #$1801 : sta.w $4310
    lda.l RawLo,x : sta $4A : lda.l RawBk,x : sta $4C
    lda.l RawN,x : sta $50 : sta $46
    jsr Send
    ; the unpacker leaves its 4 KB window at 7F:F000
    lda #$8000 : sta.w $4310
    plx : phx
    lda $46 : and #$0FFF : sta $44 : beq .full
    lda #$F000 : jsr .win
    lda.l RawLo,x : sta $4A : lda.l RawBk,x : sta $4C
    lda $46 : sec : sbc $44 : jsr Skip
    lda $44 : sta $50 : jsr Send
.full
    lda $46 : cmp #$1000 : bcc .short
    lda #$F000 : clc : adc $44 : jsr .win
    lda.l RawLo,x : sta $4A : lda.l RawBk,x : sta $4C
    lda $46 : sec : sbc #$1000 : jsr Skip
    lda #$1000 : sec : sbc $44 : sta $50 : jsr Send
.short
    lda $46 : clc : adc #$0FFF : and #$F000 : lsr : clc : adc $42 : sta $42
    lda $44 : bne + : lda #$1000 : sta $44 : +
    stz $46
    plx
    lda.l EndLo,x : sta $3E : lda.l EndBk,x : sta $40
    ldy #$0000
    plb
    rtl
.win                                    ; A = address in bank 7F for $2180
    sta.w $2181
    sep #$20 : lda #$01 : sta.w $2183 : rep #$20
    rts

; ---------------- unpacker ----------------
; $3E = 0, $40 = bank, Y = source, X = target, DB = target bank, $50 = flags with a sentinel bit
Get:
    lda [$3E],y : iny : beq + : rts
+   ldy #$8000 : inc $40
    rts

macro lzram(bk)
.grp<bk>
    cpx $44 : bcs .sj<bk>
    cpy #$FFE8 : bcs .sj<bk>
    lda [$3E],y : iny
    cmp #$FF : beq .all<bk>
    sec : ror : sta $50 : bcc .m<bk>
.l<bk>
    lda [$3E],y : iny : sta.w $0000,x : inx
    lsr $50 : beq .grp<bk> : bcs .l<bk>
.m<bk>
    rep #$20
    lda [$3E],y : iny : iny : sty $4C : sta $4A
    and #$F000 : lsr : lsr : lsr : lsr
    sep #$20 : ora $4A : rep #$20
    clc : adc $42 : stx $46
    eor #$FFFF : sec : adc $46
    and #$0FFF
    eor #$FFFF : sec : adc $46
    txy : tax
    lda $4B : and #$000F : inc : inc
    mvn $<bk>,$<bk>
    tyx : ldy $4C
    sep #$20
    lsr $50 : beq .grp<bk> : bcs .l<bk> : bra .m<bk>
.sj<bk> jmp .slow<bk>
.all<bk>
    rep #$20
    lda [$3E],y : iny : iny : sta.w $0000,x
    lda [$3E],y : iny : iny : sta.w $0002,x
    lda [$3E],y : iny : iny : sta.w $0004,x
    lda [$3E],y : iny : iny : sta.w $0006,x
    txa : clc : adc #$0008 : tax
    sep #$20
    jmp .grp<bk>
.slow<bk>                               ; near the end of the block or of a ROM bank: one flag group, item by item
    jsr .chk : bcs .done<bk>
    jsr Get : sec : ror : sta $50 : bra ++
.sn<bk>
    jsr .chk : bcs .done<bk>
    lsr $50 : bne ++ : jmp .grp<bk>
++  bcc .sm<bk>
    jsr Get : sta.w $0000,x : inx : bra .sn<bk>
.sm<bk>
    jsr Get : sta $4A : jsr Get : sta $4B
    rep #$20
    sty $4C
    lda $4A : and #$F000 : lsr : lsr : lsr : lsr
    sep #$20 : ora $4A : rep #$20
    clc : adc $42 : stx $46
    eor #$FFFF : sec : adc $46
    and #$0FFF
    eor #$FFFF : sec : adc $46
    txy : tax
    lda $4B : and #$000F : inc : inc
    mvn $<bk>,$<bk>
    tyx : ldy $4C
    sep #$20
    bra .sn<bk>
.done<bk>
    jmp .fin
endmacro

FastRam:
    phb
    ldy $3E : stz $3E
    lda $44 : pha
    sep #$20
    jsr Get : sta $46 : jsr Get : sta $47
    lda $44 : pha : plb
    rep #$20
    lda $46 : pha
    ldx $42
    clc : adc $42 : sta $54
    sec : sbc.w #144 : sta $44
    sep #$20
    lda $03,s : cmp #$7E : beq + : jmp .grp7F : +
    %lzram(7E)
    %lzram(7F)
.chk                                    ; C=1 when X reached the end ($54) or ran past it
    rep #$20
    stx $46 : lda $54 : sec : sbc $46 : beq .y
    cmp #$FF00 : bcs .y
    sep #$20 : clc : rts
.y  sep #$20 : sec : rts
.fin
    rep #$20
    sty $3E
    pla : sta $46 : tay
    pla : sta $44
    plb
    rtl

FastVram:
    phb
    ldy $3E : stz $3E
    sep #$20
    jsr Get : sta $46 : jsr Get : sta $47
    lda #$7F : pha : plb
    jsr .chunk
.grp
    cpx $44 : bcs .sj
    cpy #$FFE8 : bcs .sj
    lda [$3E],y : iny
    cmp #$FF : beq .all
    sec : ror : sta $50 : bcc .m
.l  lda [$3E],y : iny : sta.w $0000,x : inx
    lsr $50 : beq .grp : bcs .l
.m  rep #$20
    lda [$3E],y : iny : iny : sty $4C : sta $4A
    and #$F000 : lsr : lsr : lsr : lsr
    sep #$20 : ora $4A : rep #$20
    ora #$F000 : cmp #$FFEE : bcs .edge
    txy : tax
    lda $4B : and #$000F : inc : inc
    mvn $7F,$7F
    tyx : ldy $4C
    sep #$20
.next
    lsr $50 : beq .grp : bcs .l : bra .m
.sj jmp .slow
.edge                                   ; source runs over the window border
    jsr .bytes : bra .next
.all
    rep #$20
    lda [$3E],y : iny : iny : sta.w $0000,x
    lda [$3E],y : iny : iny : sta.w $0002,x
    lda [$3E],y : iny : iny : sta.w $0004,x
    lda [$3E],y : iny : iny : sta.w $0006,x
    txa : clc : adc #$0008 : tax
    sep #$20
    jmp .grp
.slow
    cpx $54 : beq .done
    jsr Get : sec : ror : sta $50 : bra ++
.sn cpx $54 : beq .done
    lsr $50 : bne ++ : jmp .grp
++  bcc .sm
    jsr Get : sta.w $0000,x : inx : bne .sn
    jsr .flush : bra .sn
.sm jsr Get : sta $4A : jsr Get : sta $4B
    rep #$20
    lda $4A : and #$F000 : lsr : lsr : lsr : lsr
    sep #$20 : ora $4A : rep #$20
    ora #$F000
    jsr .bytes : bra .sn
.done
    cpx #$F000 : beq +
    rep #$20 : txa : and #$0FFF : sta $44 : sep #$20
    jsr .dma
    bra ++
+   rep #$20 : lda #$1000 : sta $44
++  rep #$20
    stz $46
    sty $3E
    plb
    rtl
.bytes                                  ; A(16) = source; $4B = length code. Leaves A8
    phy
    tay
    sep #$20
    lda $4B : and #$0F : clc : adc #$03 : sta $4B
-   lda.w $0000,y : iny : bne + : ldy #$F000 : +
    sta.w $0000,x : inx : bne + : jsr .flush : +
    dec $4B : bne -
    ply
    rts
.flush                                  ; window full
    rep #$20 : lda #$1000 : sta $44 : sep #$20
    jsr .dma
    rep #$20 : lda $46 : sec : sbc #$1000 : sta $46 : sep #$20
.chunk                                  ; X, end ($54) and limit ($44) of the next 4 KB
    rep #$20
    ldx #$F000
    lda $46 : cmp #$1000 : bcc + : lda #$1000 : +
    clc : adc #$F000 : sta $54
    sec : sbc.w #144 : sta $44
    sep #$20
    rts
.dma                                    ; $44 bytes 7F:F000 -> VRAM $42
    lda #$80 : sta.l $802115
    rep #$20
    lda $42 : sta.l $802116 : clc : adc #$0800 : sta $42
    lda #$1801 : sta.l $804310
    lda #$F000 : sta.l $804312
    lda $44 : sta.l $804315
    sep #$20
    lda #$7F : sta.l $804314
    lda #$02 : sta.l $80420B
    rts
print "speed code end ",pc

; ---------------- map drawing ----------------
; 80:A834 redraws the 16x15 map view behind a closing window, 80:A957 / 80:A999 build one row / column.
org $80A834 : jml MapView
org $80A957 : jsl MapRow : rts
org $80A999 : jsl MapCol : rts
org $DF9000
MapPtr:                                 ; A = map row -> $26 = address of its first cell (bank $54)
    asl #5
    pha : lda.w $06BE : cmp #$0020 : beq .w32
    cmp #$0040 : beq .w64
    pla : asl : asl : bra +
.w64 pla : asl : bra +
.w32 pla
+   clc : adc $52 : sta $26
    lda $54 : sta $28
    rts
macro meta(a,b,c,d,s)
    lda.w $0000,y : and #$00FF : asl : asl : asl : clc : adc $4E
    phy : tay
    lda.w $0000,y : sta.l <a>,x
    lda.w $0002,y : sta.l <b>,x
    lda.w $0004,y : sta.l <c>,x
    lda.w $0006,y : sta.l <d>,x
    pla : clc : adc <s> : tay
    inx : inx : inx : inx
endmacro
MapRow:
    lda $0E : sta $2A
    lda $12 : jsr MapPtr
    lda $26 : clc : adc $2A : sta $26 : tay
    lda $10 : sec : sbc $0E : sta $2C
    ldx $14
    phb : sep #$20 : lda $54 : pha : plb : rep #$20
.l  %meta($7E06C0,$7E06C2,$7E0710,$7E0712,"#$0001")
    dec $2C : bpl .l
    plb
    stx $14
    rtl
MapCol:
    lda $0E : sta $2A
    lda $10 : jsr MapPtr
    lda $26 : clc : adc $2A : sta $26 : tay
    lda $12 : sec : sbc $10 : sta $2C
    ldx $14
    lda.w $06BE : sta $2A
    phb : sep #$20 : lda $54 : pha : plb : rep #$20
.l  %meta($7E06C0,$7E0710,$7E06C2,$7E0712,$2A)
    dec $2C : bpl .l
    plb
    stx $14
    rtl
MapView:
    lda.w $05B8 : sta $4E
    lda.w $05B0 : sta $52 : lda.w $05B2 : sta $54
    lda #$1000 : sta $24
    lda.w $06BA : inc : sta $10              ; map width
    lda.w $0592 : and.w $06BA : sta $0E      ; first column
    lda.w $06B6 : cmp #$00FF : bne + : stz $0E : lda.w #16 : sta $10 : +
    lda $10 : sec : sbc $0E : cmp.w #16 : bcc + : lda.w #16 : + : sta $16
    lda.w #16 : sec : sbc $16 : sta $1A      ; cells after the wrap
    stz.w $059A
    ldx #$0000
.row
    lda.w $0594 : clc : adc.w $059A : and.w $06BC : sta $18
    jsr MapPtr
    phb : sep #$20 : lda $54 : pha : plb : rep #$20
    lda $26 : clc : adc $0E : tay
    lda $16 : sta $2C : jsr .seg
    lda $1A : beq + : sta $2C : ldy $26 : jsr .seg : +
    plb
    txa : clc : adc #$0040 : tax
    inc.w $059A : lda.w $059A : cmp.w #15 : bcc .row
    rtl
.seg
    %meta($7FF000,$7FF002,$7FF040,$7FF042,"#$0001")
    dec $2C : bne .seg
    rts
print "map code end ",pc
