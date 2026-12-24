# mkstart.py FOLDER : a small start file of our own in place of the maker's, only for testing: sets the ports and starts a cartridge that begins with AB. No letters. Needs sdasz80, sdldz80
import sys,os,subprocess
open("/tmp/e.s","w").write("""	.area E (ABS)
	.org 0
	di
	ld sp,#0xff00
	ld a,#0xc1
	out (0x93),a
	ld a,#1
	out (0xb0),a
	ld hl,(0x4000)
	ld de,#0x4241
	or a
	sbc hl,de
1$:	jr nz,1$
	ld hl,(0x4002)
	jp (hl)
""")
subprocess.run("cd /tmp && sdasz80 -o e.rel e.s && sdldz80 -i e.ihx e.rel",shell=True,check=True)
b=bytearray(0x4000)
for l in open("/tmp/e.ihx"):
    r=bytes.fromhex(l.strip()[1:])
    if r[3]==0: b[r[1]<<8|r[2]:(r[1]<<8|r[2])+r[0]]=r[4:4+r[0]]
d=sys.argv[1]+"/pc6001"; os.makedirs(d,exist_ok=True)
for n,v in (("basicrom.60",bytes(b)),("upd8049.ic17",bytes(0x800)),("cgrom60.60",bytes(0x1000))): open(d+"/"+n,"wb").write(v)
