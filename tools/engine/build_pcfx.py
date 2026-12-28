# build_pcfx.py PROG OUT.cue TOOLPREFIX : writes the disc (OUT.cue, OUT.bin: one track with the name of the system, the program, and from sector 128 the music and the film) and pcfx.rom, our own start ROM (1 MB)
# that holds the program, copies it to 0x8000 and starts it, and passes the 8 interrupts on to memory as the computer's own ROM does
import sys,os,struct,subprocess,tempfile
p=open(sys.argv[1],'rb').read(); out=os.path.abspath(sys.argv[2]); P=sys.argv[3]; stem=os.path.splitext(out)[0]; p+=b"\0"*(-len(p)%4); n=(len(p)+2047)//2048
assert n<=126,'the program is too large for the disc layout'
s0=b"PC-FX:Hu_CD-ROM ".ljust(2048,b"\0")
s1=(b"PURMARK BENCHMARK".ljust(32,b"\0")+struct.pack("<IIII",2,n,0x8000,0x8000)+b"BEN\0"+b"OWN WORK, NOT FOR SALE".ljust(60,b"\0")+struct.pack("<IHH",0,0x100,1)+b"20261228").ljust(2048,b"\0")
head=(s0+s1+p).ljust(128*2048,b"\0")
with open(stem+'.bin','wb') as f:
    f.write(head)
    for name in ('music.bin','film.bin'): f.write(open(name,'rb').read())
    f.write(b"\0"*(2048*150))
open(out,'w').write('FILE "%s.bin" BINARY\n  TRACK 01 MODE1/2048\n    INDEX 01 00:00:00\n'%os.path.basename(stem))
T=tempfile.mkdtemp(); w=len(p)//4
asm=f'''	.text
s:	movhi	0xFFF0,r0,r10
	movea	0x1000,r10,r10
	movea	0x7FFF,r0,r11
	add	1,r11
	movhi	{(w+0x8000)>>16},r0,r12
	movea	{((w&0xFFFF)^0x8000)-0x8000},r12,r12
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
open(T+'/a.s','w').write(asm); subprocess.check_call([P+'as',T+'/a.s','-o',T+'/a.o']); subprocess.check_call([P+'objcopy','-O','binary','-j','.text',T+'/a.o',T+'/a.bin']); a=open(T+'/a.bin','rb').read()
r=bytearray(b"\0"*0x100000); r[:len(a)]=a; r[0x1000:0x1000+len(p)]=p
def jr(at,to): d=(to-at)&0x3FFFFFF; return struct.pack("<HH",0xA800|d>>16,d&0xFFFF)
for l in range(8,16): a=0xFFFFFE00+l*16; r[a&0xFFFFF:(a&0xFFFFF)+4]=jr(a,0x7FE0-(l-7)*4)
r[0xFFFF0:0xFFFF4]=jr(0xFFFFFFF0,0xFFF00000); open(os.path.join(os.path.dirname(out),'pcfx.rom'),'wb').write(r)
print('game: program',len(p)//1024,'KB, disc',os.path.getsize(stem+'.bin')//1024,'KB')
