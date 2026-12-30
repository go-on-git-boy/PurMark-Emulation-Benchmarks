rays:	lda yaw
	ldb #NCOL
	mul
	addb rays_n
	adca #0
	aslb
	rola
	addd #dirs
	std yp
	lda yaw
	suba #8
	anda #31
	ldb #NCOL
	mul
	addb rays_n
	adca #0
	aslb
	rola
	addd #dirs
	tfr d,u
	ldy yp
	lda #$C8
	tfr a,dp
	setdp $C8
	lda qh
	asla
	asla
	asla
	asla
	ora ph
	ldx #mazem
	leax a,x
	stx cellp
	lda ql
	sta fy
	coma
	sta fyr
	lda pl
	sta fx
	coma
	sta fxr
	ldb rays_n
	stb col
	addb rays_k
	stb cole
@1:	ldx cellp
	ldd ,y++
	stb ddx
	tsta
	bmi @2
	lda fxr
	mul
	sta sx
	ldd ,u++
	stb ddy
	tsta
	bmi @3
	lda fyr
	mul
	tfr a,b
@ppl:	cmpb sx
	blo @ppy
	leax 1,x
	lda ,x
	bne @pph
	lda sx
	adda ddx
	bcc @ppn
	lda #255
@ppn:	sta sx
	bra @ppl
@ppy:	leax 16,x
	lda ,x
	lbne @hy
	addb ddy
	bcc @ppl
	ldb #255
	bra @ppl
@pph:	lbra @hx
@3:	lda fy
	mul
	tfr a,b
@pml:	cmpb sx
	blo @pmy
	leax 1,x
	lda ,x
	bne @pmh
	lda sx
	adda ddx
	bcc @pmn
	lda #255
@pmn:	sta sx
	bra @pml
@pmy:	leax -16,x
	lda ,x
	lbne @hy
	addb ddy
	bcc @pml
	ldb #255
	bra @pml
@pmh:	lbra @hx
@2:	lda fx
	mul
	sta sx
	ldd ,u++
	stb ddy
	tsta
	bmi @5
	lda fyr
	mul
	tfr a,b
@mpl:	cmpb sx
	blo @mpy
	leax -1,x
	lda ,x
	bne @mph
	lda sx
	adda ddx
	bcc @mpn
	lda #255
@mpn:	sta sx
	bra @mpl
@mpy:	leax 16,x
	lda ,x
	lbne @hy
	addb ddy
	bcc @mpl
	ldb #255
	bra @mpl
@mph:	lbra @hx
@5:	lda fy
	mul
	tfr a,b
@mml:	cmpb sx
	blo @mmy
	leax -1,x
	lda ,x
	bne @mmh
	lda sx
	adda ddx
	bcc @mmn
	lda #255
@mmn:	sta sx
	bra @mml
@mmy:	leax -16,x
	lda ,x
	lbne @hy
	addb ddy
	bcc @mml
	ldb #255
	bra @mml
@mmh:	lbra @hx
@hy:	lda #128
	sta cell
	bra @h
@hx:	clr cell
	ldb sx
@h:	stb dep
	ldx #PHQ
	abx
	lda ,x
	ldb col
	ldx #nh
	abx
	sta ,x
	lda dep
	lsra
	lsra
	ora cell
	sta nk-nh,x
	incb
	stb col
	cmpb cole
	lbne @1
	lda #$D0
	tfr a,dp
	setdp $D0
	rts
take:	ldx #nh
	ldy #rh
	ldb #NCOL
@1:	lda nk-nh,x
	sta rk-rh,y
	lda ,x+
	sta ,y+
	decb
	bne @1
	rts
