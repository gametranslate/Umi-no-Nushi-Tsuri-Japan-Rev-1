; Umi no Nushi Tsuri - FE font VWF text engine (bank B5 = unused bank of the original ROM)
lorom
!FONT = $C0        ; C0/C1 shadow set (shift 0-3 / 4-7), C2/C3 plain set
!TBA  = $C4        ; text for old bank 86 pointers >= $8000
!TBB  = $C5        ; text for old bank 86 pointers <  $8000 (|$8000)
!TBF  = $C6        ; fish dictionary (old bank 87)
!DP   = $1E80
!SP0 = $00
!SV0 = $04
!NEST = $08
!PEN = $0A
!LIM = $0C
!IND = $0E
!BASE = $10
!STR = $12
!FLG = $14          ; bit0 shadow, bit1 typewriter
!GP0 = $16
!GP1 = $19
!GP2 = $1C
!GP3 = $1F
!T0  = $22
!T1  = $24
!CH  = $26
!LIN = $28
!SAV = $2A          ; 10 bytes: !SP0,!SV0,!NEST copy for word measuring
!NUM = $34          ; number string
!XT  = $3C
!RST = $40        ; rest of a long letter
!CPX = $44        ; centred start position + 1 (0 = off)
!TLN = $46        ; length of a map tag
!CNT = $48        ; letters typed since the last upload

; ---------------- hooks -----------------
org $82843B
    jsl InstDraw
    rts
org $828956
    jsl TypeDraw
    rts
org $82B1A1
    jsl BigDraw
    rts
org $82EC00
ScrollGate:
    jsr $89E0                           ; arrow, wait for a button, scroll one line
    rtl
ScrollOn:
    jsr $8A20                           ; scroll one line without waiting
    rtl
org $B58000
; ---- instant text in the text box (24 tiles per line) ----
InstDraw:
    phd : phb : phx : phy
    jsr Setup
    lda #$0001 : sta !FLG
    lda.w #24 : sta !STR
    jsr RunAll
    ply : plx : plb : pld
    rtl
; ---- two-line record list: names start 3 px further, clear of the scroll arrows ----
ListDraw:
    phd : phb : phx : phy
    stz $18
    jsr Setup
    lda.w #3 : sta !IND : sta !PEN
    lda #$0001 : sta !FLG
    lda.w #24 : sta !STR
    jsr RunAll
    ply : plx : plb : pld
    rtl
; ---- typewriter ----
TypeDraw:
    phd : phb : phx : phy
    jsr Setup
    lda #$0003 : sta !FLG
    lda.w #24 : sta !STR
    lda.w #192 : sta !LIM               ; first line: full width; the later ones keep the last tile for the arrow
    stz !CNT
    jsr RunAll
    jsr TypeShow
    ply : plx : plb : pld
    rtl
; ---- full screen menus: 32 tiles per line, word wrap at $1E ----
BigDraw:
    phd : phb : phx : phy
    jsr Setup
    ; start position
    lda.w $0018 : and #$003F : asl #2 : sta !PEN
    lda.w $001C : and #$003F : asl #2 : sta !IND
    lda.w $0018 : and #$00C0 : lsr : sta !BASE
    lda !CPX : beq + : dec : sta !PEN : stz !CPX : +
    stz !RST
    lda.w $001E : cmp #$0041 : bcc + : lda #$0040 : +
    asl #2 : sta !LIM
    stz !FLG
    lda $0D,s                 ; return address inside bank 81 (caller of jsl $828014)
    cmp #$8A00 : bcc .no
    cmp #$A000 : bcc .sh
    cmp #$D380 : bcc .no
    cmp #$D980 : bcs .no
.sh lda #$0001 : sta !FLG
.no lda.w #32 : sta !STR
    jsr RunAll
    ply : plx : plb : pld
    rtl

Setup:
    lda.l $000012 : sta.l !DP+!SP0
    lda.l $000014 : sta.l !DP+!SP0+2
    lda #!DP : tcd
    pea $8080 : plb : plb
    jsr MapSrc
    stz !NEST : stz !PEN : stz !LIM : stz !IND : stz !BASE : stz !LIN
    rts

; translate an old (bank,pointer) pair to the new text banks
MapSrc:
    lda !SP0+2 : and #$00FF
    cmp #$0086 : beq .b86
    cmp #$0087 : beq .b87
    rts
.b87 lda.w #!TBF : sta !SP0+2
    rts
.b86 lda !SP0 : bmi +
    ora #$8000 : sta !SP0
    lda.w #!TBB : sta !SP0+2
    rts
+   lda.w #!TBA : sta !SP0+2
    rts

RunAll:
.loop
    lda !LIM : beq .nowrap
    jsr WordWrap
    bcs .nl                             ; typewriter: the wrap is a real line break (the box may have to scroll)
.nowrap
    jsr GetC
    cmp #$0000 : beq .done
    cmp #$00CC : beq .nl
    cmp #$000B : beq .pos
    jsr Fit
    jsr DrawChar
    lda !FLG : and #$0002 : beq .loop
    jsr TypeWait
    bra .loop
.pos
    lda [!SP0] : and #$00FF : dec : sta !BASE : inc !SP0
    lda [!SP0] : and #$00FF : dec : sta !PEN : inc !SP0
    bra .loop
.nl lda !FLG : and #$0002 : bne .tnl
    jsr NewLine
    lda !STR : cmp.w #32 : bne .loop
    lda !BASE : cmp #$0080 : bcc .loop     ; buffer full (4 lines): keep the rest for a second pass
    lda !FLG : and #$0004 : bne .loop
    lda !SP0 : sta !RST : lda !SP0+2 : sta !RST+2
    rts
.tnl
    lda.w #184 : sta !LIM
    lda !LIN : bne .scroll
    jsr NewLine
    bra .loop
.scroll
    jsr TypeShow
    jsr CallScroll
    lda !IND : sta !PEN
    lda.w #24 : sta !BASE
    jmp .loop
.done
    rts

Fit:                                    ; a single word longer than the line: break inside it
    ldx !LIM : beq +
    pha : jsr CharW : clc : adc !PEN : dec : cmp !LIM : bcc ++ : beq ++
    jsr NewLine
++  pla
+   rts
NewLine:
    lda !IND : sta !PEN
    lda !BASE : clc : adc !STR : sta !BASE
    inc !LIN
    rts

; next character, expanding inserted names/numbers
GetC:
    lda [!SP0] : and #$00FF : beq .end
    inc !SP0
    cmp #$000B : bcc .dig
    cmp #$00CD : bcc .ret
    cmp #$00DC : bcs .ret
    pha
    lda !SP0 : sta !SV0
    lda !SP0+2 : sta !SV0+2
    lda #$0001 : sta !NEST
    pla
    sec : sbc #$00CD : asl : phx : tax
    jsr (.tab,x)
    plx
    bra GetC
.dig clc : adc #$002F
.ret rts
.end lda !NEST : beq .z
    stz !NEST
    lda !SV0 : sta !SP0
    lda !SV0+2 : sta !SP0+2
    bra GetC
.z  lda #$0000
    rts
.tab dw .cd,.ce,.cf,.d0,.d1,.d2,.d3,.d4,.d5,.d6,.d7,.d8,.d9,.da,.db
.cd lda #$1452 : sta !SP0 : stz !SP0+2 : rts
.ce lda.w $1D26 : bra .p86
.cf lda.w $1D3A : bra .p86
.d1 lda.w $1D60 : bra .p86
.d2 lda.w $1D4A : bra .p86
.d3 lda.w $1D78 : bra .p86
.d5 lda.w $1D88 : bra .p86
.d6 lda.w $1D92 : bra .p86
.d7 lda.w $0C58 : bra .p86
.d9 lda.w $1E2A : bra .p86
.db lda.w $1E44 : bra .p86
.d8 lda.w $1D08 : sta !SP0 : lda #$0087 : sta !SP0+2 : jmp MapSrc
.p86 sta !SP0 : lda #$0086 : sta !SP0+2 : jmp MapSrc
.d0 lda #.nul : sta !SP0 : lda #$00B5 : sta !SP0+2 : rts
.nul db 0,0
.d4 lda.w $0C56 : bra .num
.da lda.w $0C54
.num
    phy
    pha
    lda.l $00003E : sta !XT : lda.l $000040 : sta !XT+2
    pla
    phd : pea $0000 : pld
    sta $3E
    pei ($42) : pei ($44) : pei ($46) : pei ($48) : pei ($4A) : pei ($4C) : pei ($4E)
    jsl $8085B8
    lda $42 : sta.l !DP+!NUM
    lda $44 : sta.l !DP+!NUM+2
    lda $46 : sta.l !DP+!NUM+4
    lda #$0000 : sta.l !DP+!NUM+6
    pla : sta $4E : pla : sta $4C : pla : sta $4A : pla : sta $48 : pla : sta $46 : pla : sta $44 : pla : sta $42
    pld
    lda !XT : sta.l $00003E : lda !XT+2 : sta.l $000040
    ply
    lda #!DP+!NUM : sta !SP0 : stz !SP0+2
    rts

; skip to the next line when the coming word does not fit
WordWrap:
    lda !NEST : beq +                     ; end of an inserted name/number: go back to the sentence first,
    lda [!SP0] : and #$00FF : bne +       ; or the space behind it is never seen as a place to break
    stz !NEST
    lda !SV0 : sta !SP0 : lda !SV0+2 : sta !SP0+2
+   lda !PEN : cmp !IND : beq .r          ; at line start: nothing to do
    lda [!SP0] : and #$00FF : cmp #$0020 : bne .r   ; only decide at a space
    ldx #$0008
-   lda !SP0,x : sta !SAV,x : dex : dex : bpl -
    lda !PEN : sta !T1
    jsr GetC                            ; the space
    jsr CharW : clc : adc !T1 : sta !T1
.m  jsr GetC
    cmp #$0000 : beq .e
    cmp #$00CC : beq .e
    cmp #$0020 : beq .e
    jsr CharW : clc : adc !T1 : sta !T1
    bra .m
.e  ldx #$0008
-   lda !SAV,x : sta !SP0,x : dex : dex : bpl -
    lda !LIM : cmp !T1 : bcs .r
    jsr GetC                            ; swallow the space
    lda !FLG : and #$0002 : bne .tw
    jsr NewLine
.r  clc
    rts
.tw sec
    rts

CharW:                                  ; A=char -> A=width
    sec : sbc #$0020 : and #$007F : tax
    lda.l Widths,x : and #$00FF
    rts

; one tile column of a glyph: rows 3-12 always, rows 2 and 13-15 only for the few letters that have ink there
macro gset(r,g,o)
    lda.w $0000+<g>+<r>,y : ora.l $7FF001+<o>,x : sta.l $7FF001+<o>,x
endmacro
macro gclr(r,g,o)
    lda.w $0020+<g>+<r>,y : and.l $7FF000+<o>,x : sta.l $7FF000+<o>,x
endmacro
macro gmain(m,g)
    %<m>(3,<g>,$006) : %<m>(4,<g>,$008) : %<m>(5,<g>,$00A) : %<m>(6,<g>,$00C) : %<m>(7,<g>,$00E)
    %<m>(8,<g>,$100) : %<m>(9,<g>,$102) : %<m>(10,<g>,$104) : %<m>(11,<g>,$106) : %<m>(12,<g>,$108)
endmacro
macro gext(m,g)
    %<m>(2,<g>,$004) : %<m>(13,<g>,$10A) : %<m>(14,<g>,$10C) : %<m>(15,<g>,$10E)
endmacro
DrawChar:
    sec : sbc #$0020 : and #$007F : sta !CH
    bne + : jmp .adv : +                ; space
    lda !FLG : and #$0004 : beq + : jmp .adv : +
    phb
    lda !PEN : lsr #3 : clc : adc !BASE : sta !T0
    jsr TileOff
    lda !PEN : and #$0003 : lsr : ror : ror : ror : sta !GP0   ; shift 0-3 -> $2000 steps
    lda !CH : xba : lsr : lsr : ora !GP0 : ora #$8000 : tay
    sep #$20
    lda !PEN : and #$04 : lsr : lsr : ora.b #!FONT : sta !GP0
    lda !FLG : lsr : bcs + : lda !GP0 : adc #$02 : sta !GP0 : +
    lda !GP0 : pha : plb
    %gmain(gset,0)
    lda !FLG : lsr : bcc + : jsr .sh0 : +
    phx : ldx !CH : lda.l GlyphExt,x : plx : sta !GP0
    lsr : bcc + : jsr .ex0 : +
    lda !GP0 : lsr : sta !T1 : lda !PEN : and #$07 : clc : adc !T1 : cmp #$09 : bcc .one   ; GlyphExt = ink width*2 + extra-row flag
    jsr .second
.one
    rep #$20
    plb
.adv
    ldx !CH : lda.l Widths,x : and #$00FF : clc : adc !PEN : sta !PEN
    rts
.sh0 %gmain(gclr,0)
    rts
.ex0 %gext(gset,0)
    lda !FLG : lsr : bcs + : rts : +
    %gext(gclr,0)
    rts
.second
    rep #$20 : lda !T0 : inc : jsr TileOff : sep #$20
    %gmain(gset,16)
    lda !FLG : lsr : bcc + : jsr .sh1 : +
    lda !GP0 : lsr : bcc + : jsr .ex1 : +
    rts
.sh1 %gmain(gclr,16)
    rts
.ex1 %gext(gset,16)
    lda !FLG : lsr : bcs + : rts : +
    %gext(gclr,16)
    rts
TileOff:                                ; A=tile -> X=buffer offset
    pha : and #$000F : asl #4 : sta !T1
    pla : and #$0070 : asl #5 : ora !T1 : tax
    rts

; typewriter speed: 2 letters per frame, 8 while A/B is held (was 1 letter per 2 frames)
TypeWait:
    pha
    inc !CNT
    lda.w $0222 : and #$8080 : beq + : lda.w #6 : +
    clc : adc.w #2 : sta !T0
    lda !CNT : cmp !T0 : bcc +
    jsr TypeShow
+   pla
    rts
TypeShow:                               ; show what is in the buffer
    lda !CNT : beq +
    stz !CNT
    jsr Upload
    phy : jsl $808590 : ply
+   rts
Upload:                                 ; = 82:89C7
    phd : pea $0000 : pld
    lda #$1F00 : sta $46 : lda #$F000 : sta $42 : lda #$007F : sta $44
    lda #$0600 : sta $3E
    jsl $8085D4
    pld
    rts
; the original waited at every line; now one press brings two new lines (LIN 1 = both lines unread, 2 = one line follows)
CallScroll:
    lda !LIN : cmp #$0002 : beq .on
    lda #$0002 : sta !LIN
    phd : pea $0000 : pld
    jsl ScrollGate
    pld
    rts
.on lda #$0001 : sta !LIN
    phd : pea $0000 : pld
    jsl ScrollOn
    pld
    rts


; ---------------- menu helpers ----------------
; $12/$14 = string -> start position that centres it in 128 px
CalcCenter:
    phd : phb : phx : phy
    jsr Setup
    stz !T1
-   jsr GetC : cmp #$0000 : beq +
    jsr CharW : clc : adc !T1 : sta !T1 : bra -
+   lda #$0081 : sec : sbc !T1 : lsr : inc : sta !CPX
    ply : plx : plb : pld
    lda #$0000 : sta $18
    rtl
; cursor x of the name entry screen (after the last letter)
NameCursor:
    phd : phb : phx : phy
    lda $12 : pha : lda $14 : pha
    lda #$1452 : sta $12 : stz $14
    jsr Setup
    lda.w #8 : sta !T1
-   jsr GetC : cmp #$0000 : beq +
    jsr CharW : clc : adc !T1 : sta !T1 : bra -
+   lda !T1 : cmp.w #65 : bcc + : lda.w #64 : + : tax
    pla : sta.l $000014 : pla : sta.l $000012
    txa
    ply : plx : plb : pld
    sta.w $021C
    rtl
; name entry grid: 24 x 24 px cells
NameY:                                  ; cursor line
    lda.l $7F09BA : beq + : asl #3 : sta $0E : asl : clc : adc $0E : adc.w #$0004
+   clc : adc.w #$0018
    rtl
NameX:                                  ; $0E = A = column*8
    asl : clc : adc $0E : sec : sbc.w #3
    rtl
NameHL:                                 ; $3E = line, $42 = column, C = highlight on
    lda.w #$1C00 : bcs + : lda.w #0 : + : sta $0E
    lda.w #6 : sta $12 : lda.w #3 : sta $14
    lda $3E : bne +
    dec $14 : lda $42 : cmp.w #8 : bne + : asl $12          ; End: two columns, two lines
+   lda $3E : asl #6 : sta $46 : asl : clc : adc $46 : adc.w #$00C0 : sta $46
    lda $42 : asl : clc : adc $42 : asl : adc $46 : adc.w #2 : tax
    lda $14 : sta $10
.row ldy.w #0
-   lda.l $7FA000,x : and.w #$E3FF : ora $0E : sta.l $7FA000,x
    inx : inx : iny : iny : cpy $12 : bcc -
    txa : clc : adc.w #$0040 : sec : sbc $12 : tax
    dec $10 : bne .row
    lda $46 : clc : adc.w #$A000 : sta $42 : lda.w #$007F : sta $44
    lda $14 : asl #6 : sta $3E
    lda $46 : lsr : clc : adc.w #$1000 : sta $46
    jsl $8085D4
    rtl
; Yes / No box: its place depends on what else is on the screen
!YNM = $7E1EFC
YesNoWin:
    lda $0D,s                           ; who asked (return address in bank 83)
    cmp.w #$99EB : beq .give : cmp.w #$9C41 : beq .give
    cmp.w #$9F48 : beq .fish
    cmp.w #$88F5 : beq .shop : cmp.w #$8A5D : beq .shop : cmp.w #$8C08 : beq .shop : cmp.w #$8DAA : beq .shop
    cmp.w #$90B8 : beq .shop : cmp.w #$9279 : beq .shop : cmp.w #$93EA : beq .shop : cmp.w #$952E : beq .shop
    lda.w #1 : bra .set
.shop lda.w #0 : bra .set
.fish lda.w #3 : bra .set
.give lda.w #$0024 : sta.l $7E1436       ; take the Give box away: it would show only half of its words
    jsl $828008
    lda.w #$001D : sta.l $7E1436
    lda.w #2
.set sta.l !YNM
YNLoad:
    asl #2 : phx : tax
    lda.l YNWin,x : sta $0E : lda.l YNWin+2,x : sta $10
    plx
    rtl
WinPtr:                                 ; closing: record X -> $0E/$10
    cpx.w #29*10 : beq +
    lda.l $82ADFB,x : sta $0E : lda.l $82ADFD,x : sta $10
    rtl
+   lda.l !YNM : and.w #3 : bra YNLoad
YNTab:                                  ; cursor places
    lda.l !YNM : cmp.w #2 : bcs + : lda #$8776 : sta $16 : rtl
+   lda.w #YNGive : sta $16 : rtl
; name keyboard: $16 = index, character table
NameKeys:
    lda.w #KeyTab : sta $12
    lda #$00B5 : sta $14
    rtl
BoardKey:
    lda.w #BoardTab : sta $12
    lda #$00B5 : sta $14
    lda.l $7F09C2 : and #$0001 : beq + : lda.w #50 : +
    clc : adc $16 : tay
    rtl
; message board: measure the message at $111A
MsgMeasure:
    php : rep #$30
    phd : phb : phx : phy
    lda $12 : pha : lda $14 : pha
    lda #$111A : sta $12 : stz $14
    jsr Setup
    lda #$0004 : sta !FLG
    lda.w #16 : sta !PEN : sta !IND
    lda.w #240 : sta !LIM
    lda.w #32 : sta !STR
    jsr RunAll
    lda !PEN : sec : sbc.w #16 : bcs + : lda #$0000 : + : sta.l $7F09CA
    lda !LIN : cmp #$0003 : bcc + : lda #$0002 : + : sta.l $7F09CC
    ldy #$0000
    sep #$20
-   lda.w $111A,y : beq + : iny : bra -
+   rep #$20
    tya : sta.l $000018 : tax
    lda !LIN : cmp #$0002 : bcc .free : bne .full
    lda !PEN : cmp.w #224 : bcs .full
.free
    cpx #$005C : bcs .full
    txa : bra .set
.full
    lda #$0054 : bra .set2
.set
    cmp #$0054 : bne .set2 : inc
.set2
    sta.l $00001C
    pla : sta.l $000014 : pla : sta.l $000012
    ply : plx : plb : pld
    plp
    rtl
; letters: text pointer directly from the text bank
LetterPtr:
    lda [$0E],y : sta $12
    lda #$0086 : sta $14
    rtl
LetterRest:                             ; $1E = 0 when everything fitted into four lines
    lda.w !DP+!RST : sta $1E
    rtl
LetterRestPtr:
    lda.w !DP+!RST : sta $12
    lda.w !DP+!RST+2 : and #$00FF : sta $14
    rtl
; map page: short 8x8 name tags
Tag:                                    ; X = offset in the page's fish list $7F08D4; one packed 5x7 tag, up to 9 tiles
    phx
    lda.l $7F08D4,x : lsr : sta $16
    asl #3 : clc : adc $16 : asl #4 : clc : adc $16   ; *145
    clc : adc.l TagT : sta $12
    lda.l TagT+2 : sta $14
    lda [$12] : and #$00FF : sta $18    ; tiles
    lda.l $7F08D4,x : tax
    lda.w $1A24,x : asl #3 : sta $16
    lda.w $1944,x : lsr #2 : and #$FFFE : pha
    lda #$001E : sec : sbc $18 : asl
    cmp $01,s : bcs + : sta $01,s
+   pla : clc : adc $16 : sta $16
    lsr : clc : adc #$1000 : sta [$1C]
    txa : lda $01,s : sec : sbc $0E : lsr ; slot
    pha : asl #3 : clc : adc $01,s : sta $01,s   ; slot*9
    clc : adc #$2A00 : pha
    lda $16 : clc : adc #$B802 : tax
    ldy $18
    pla
-   sta.l $7F0000,x : inc : inx #2 : dey : bne -
    pla : asl #4 : clc : adc #$F000 : tax
    ldy #$0001
-   lda [$12],y : sta.l $7F0000,x : inx #2 : iny #2 : cpy #$0091 : bcc -
    lda #$007F : sta $18                ; as the original leaves it
    lda $01,s : inc #2 : cmp $1A : bcc +
    lda #$F000 : sta $42 : lda #$007F : sta $44
    lda #$0900 : sta $3E : lda #$3000 : sta $46
    jsl $8085D4 : jsl $808590
+   plx
    rtl
TagT = $B5BFFA
; copy a fish name for the two-line record window (old: raw copy from bank 87)
; CGRAM: the third colour of the text palette becomes the letters' shadow
PalHook:                                ; A8, NMI; DMA registers are ready
    lda #$01 : sta.w $420B
    phx : phb
    lda.w $020A : bne .out
    lda.w $0206 : pha : plb
    ldx.w $0204 : bra .chk2
.chk2
    ; DB = source bank: read the word of colour 29
    rep #$20
    lda.w $003A,x : cmp #$3084 : bne .no
    sep #$20
    lda #$80 : pha : plb
    lda #$1E : sta.w $2121 : stz.w $2122 : stz.w $2122
    bra .out
.no sep #$20
.out
    plb : plx
    rtl
PalHook2:                               ; animated palette copy at $08A0
    rep #$20
    lda.w $08DA : cmp #$3084 : bne + : stz.w $08DC
+   sep #$20
    lda #$01 : sta.w $420B
    rtl

; shop: name of the goods (table text in the new banks) + a second line with the price
ShopName:
    lda $12 : bmi + : ora #$8000 : sta $12 : lda.w #!TBB : bra ++
+   lda.w #!TBA
++  sta $14
    ldx #$0000 : txy
    sep #$20
-   lda [$12],y : beq + : sta.w $0C04,y : iny : bra -
+
.cp lda.l .price,x : sta.w $0C04,y : beq .fin : iny : inx : bra .cp
.fin
    rep #$20
    lda #$0C04 : sta $12 : stz $14
    lda #$0003 : sta.w $1436
    jsl $828004
    rtl
.price
    db $CC,$DA," yen",$00
; title: extra layer BG2 with the web address (map $0800, tiles $1000)
UrlLoad:
    jsl $8085BC
    lda.l UrlT : sta $42 : lda.l UrlT+2 : sta $44
    lda.l UrlT+4 : sta $3E : lda #$1000 : sta $46 : jsl $8085BC
    lda.l UrlT+6 : sta $42 : lda.l UrlT+8 : sta $44
    lda #$0800 : sta $3E : sta $46 : jsl $8085BC
    rtl
UrlT = $B5BFF0
YNWin = $B5BFE0
; DMA of one unpacked block: the original writes the registers through DB, which only
; works for data in banks 80-BF; the new graphics live in C7+

Widths:
    incbin "../tmp/widths.bin"
GlyphExt:
    incbin "../tmp/glyphext.bin"
print "engine code end ",pc
assert pc() <= $B5BFE0
; ---------------- patches in the original code ----------------
incsrc "speed.asm"
incsrc "sound.asm"
org $808C33 : jsl PalHook : nop
org $808CD9 : jsl PalHook2 : nop
; file select: default names come from the new text bank
org $81A143 : lda.w #!TBA
; name entry
org $818141 : jsl UrlLoad
org $8199B7 : lda #$0007
org $8199C2 : cmp #$0008
org $8199F8 : cmp #$0007
org $8199FD : lda #$0007
org $819A5B : jsl NameY : bra $06
org $819A73 : jsl NameX
org $819A9C : lda.l $7F09BA : sta $3E : lda.l $7F09B8 : sta $42 : sec : jsl NameHL : rts
org $819B2D : lda.l $7F09BE : sta $3E : lda.l $7F09BC : sta $42 : clc : jsl NameHL : rts
org $819BF7 : cmp #$0008
org $819C06 : cmp #$0010
org $819C56 : jsl NameCursor : db $80,$10
org $819D8B : jsl NameKeys : nop : nop : nop : nop : nop : nop : nop : nop : nop : nop
org $819D9B : cpy #$00FF
; notebook
org $81B835 : lda #$0C00
org $81BC16 : jsl CalcCenter : db $80,$12
org $81B182 : dw $291E                     ; arrow on the notebook map
org $81BB63 : jsl Tag : rts
; letters
org $81DDC9 : jsl LetterPtr : db $80,$12
org $81DE0C : jsl LetterRest : nop
org $81DE2A : jsl LetterRestPtr : db $80,$0B
; message board
org $81DEC2 : jsl MsgMeasure : rts
org $81DF45 : jsl MsgMeasure : rts
org $81CFF1 : nop : nop : nop
org $81CDB6 : lda #$3F
org $81CDD7 : lda #$21
org $81CDF8 : lda #$2C
org $81CE19 : lda #$2E
org $81CF1A : lda #$20
org $81D041 : lda #$2D
org $81CE30
    ldx $18 : sep #$20 : lda #$27 : sta.w $111A,x : lda #$00 : sta.w $111B,x : rep #$20
    lda #$0004 : sta.w $0586 : jsr $D070 : jmp $CF71
org $81CE91
    ldx $18 : sep #$20 : lda #$22 : sta.w $111A,x : lda #$00 : sta.w $111B,x : rep #$20
    lda #$0004 : sta.w $0586 : jsr $D070 : jmp $CF71
org $81D228 : lda #$0000                 ; two keyboards only
org $81D2A2 : jsl BoardKey : nop : nop : nop
org $8397F4 : jsl ShopName : rts
org $82A6C3 : jsl YesNoWin : bra $04
org $82AD8B : jsl WinPtr : bra $06
org $83C4CB : jsl YNTab : nop
org $83F000
YNGive: dw 2,1,1,2,1,4
; fish names copied for the record window
org $82A466 : lda.w #!TBF
org $82A4D0 : jsl ListDraw : nop
org $82A4A0 : lda.w #!TBF
org $B5C000
KeyTab:
    incbin "../tmp/keys.bin"
BoardTab:
    incbin "../tmp/board.bin"
org $C08000
    incbin "../tmp/font0.bin"
org $C18000
    incbin "../tmp/font1.bin"
org $C28000
    incbin "../tmp/font2.bin"
org $C38000
    incbin "../tmp/font3.bin"
