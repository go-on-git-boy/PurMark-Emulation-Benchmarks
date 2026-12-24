_note::	out (0x06),a		; into the latch, and reading port 3 hands it to the sound chip
	in a,(0x03)
	ret
