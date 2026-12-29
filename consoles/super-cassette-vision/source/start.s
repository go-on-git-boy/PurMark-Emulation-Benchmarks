
	org 0x8000
	db 0x48
go:	di
	mvi v,0xFF
	lxi sp,0x3020
	mvi a,0xFF
	mov mk,a
	mvi a,0x40
	mov mc,a
	mvi a,8
	mov pc,a
	lxi hl,0xFF80
	mvi b,127
	mvi a,0
go1:	stax hl+
	dcr b
	jmp go1
	jmp main
