; the last bytes of the cartridge. FF at BFFD: start at once, without the console's own title
	.import start
	.segment "HEAD"
	.res 21,0
	.byte $FF
	.word start
