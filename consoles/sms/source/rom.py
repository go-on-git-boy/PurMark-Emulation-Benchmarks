# rom.py sms|gg game.ihx OUT : program, music and pictures in one file
import sys
b=bytearray(32768); top=0
for l in open(sys.argv[2]):
    r=bytes.fromhex(l[1:].strip())
    if r[3]==0 and r[0]: a=r[1]<<8|r[2]; b[a:a+r[0]]=r[4:4+r[0]]; top=max(top,a+r[0])
print('program ends at',hex(top)); assert top<0x4000
b+=open('music.pak','rb').read()+open(sys.argv[1]+'/pics.bin','rb').read(); n=1<<20
while n<len(b): n*=2
b+=bytes(n-len(b)); b[0x7FF0:0x7FFA]=b"TMR SEGA\0\0"; b[0x7FFF]=0x7C if sys.argv[1]=='gg' else 0x4C; s=sum(b[:0x7FF0])&65535; b[0x7FFA]=s&255; b[0x7FFB]=s>>8; open(sys.argv[3],'wb').write(b)
