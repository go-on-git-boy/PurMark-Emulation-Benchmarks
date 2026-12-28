; boot.s : ca65. The file's head, the small loader of the cc65 library (zlib license) and the program
	.forceimport __EXEHDR__,__BOOTLDR__,__DEFDIR__
	.segment "STARTUP"
	.incbin "game.bin"
	.segment "LOWCODE"
	.segment "ONCE"
	.segment "BSS"
	.res 1
