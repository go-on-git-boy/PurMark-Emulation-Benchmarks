# rom.py PROG OUTDIR : a start ROM of our own for tests (1 MB): copies the program from itself to 0x8000 and starts it, and passes the 8 interrupts on to memory as the computer's own ROM does
import sys,os,struct,subprocess,tempfile
p=open(sys.argv[1],'rb').read(); assert len(p)<0xFE000; T=tempfile.mkdtemp()
asm=f'''	.text
s:	movhi	0xFFF0,r0,r10
	movea	0x1000,r10,r10
	movea	0x7FFF,r0,r11
	add	1,r11
	movhi	{len(p)>>18},r0,r12
	movea	{(len(p)//4&0xFFFF)-(0x10000 if len(p)//4&0x8000 else 0)},r12,r12
	{"movhi 1,r12,r12" if len(p)//4&0x8000 else "nop"}
1:	ld.w	0[r10],r13
	st.w	r13,0[r11]
	addi	4,r10,r10
	addi	4,r11,r11
	add	-1,r12
	bne	1b
	movea	0x7FFF,r0,r11
	add	1,r11
	jmp	[r11]
'''
open(T+'/a.s','w').write(asm); subprocess.check_call(['v810-as',T+'/a.s','-o',T+'/a.o']); subprocess.check_call(['v810-objcopy','-O','binary','-j','.text',T+'/a.o',T+'/a.bin']); a=open(T+'/a.bin','rb').read()
r=bytearray(b"\0"*0x100000); r[:len(a)]=a; p+=b"\0"*(-len(p)%4); r[0x1000:0x1000+len(p)]=p
def jr(at,to): d=(to-at)&0x3FFFFFF; return struct.pack("<HH",0xA800|d>>16,d&0xFFFF)
for l in range(8,16): a=0xFFFFFE00+l*16; r[a&0xFFFFF:(a&0xFFFFF)+4]=jr(a,0x7FE0-(l-7)*4)
r[0xFFFF0:0xFFFF4]=jr(0xFFFFFFF0,0xFFF00000); os.makedirs(sys.argv[2],exist_ok=True); open(sys.argv[2]+'/pcfx.rom','wb').write(r)
