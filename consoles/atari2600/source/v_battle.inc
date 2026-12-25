	.zeropage
	.org own
g0:	.res 2		; shapes of both small sprites, rows 23 to 76
g1:	.res 2
lim:	.res 1		; where the loop ends
nx:	.res 2		; and what comes then
xu:	.res 2		; kittens: places of the upper ones
xm:	.res 2		; and of the lower ones
bx:	.res 2		; the band
wl:	.res 54		; what is between the loudspeakers, rows 23 to 76
	.code
