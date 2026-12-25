	.zeropage
	.org own
g0:	.res 2		; the stack of cars at the left
g1:	.res 2		; and at the right
xl:	.res 1		; where they are
xr:	.res 1
ph:	.res 1		; how far the teeth have come, 0 to 6
rt:	.res 58		; the colour of the teeth, row by row
	.code
