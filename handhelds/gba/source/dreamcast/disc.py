# disc.py FOLDER PROGRAM.bin 1/1 : the smallest disc image that starts, as .gdi with three tracks
import struct,sys,os
out,binf,num=sys.argv[1:4]; L=45000
be=lambda n:struct.pack('<I',n)+struct.pack('>I',n); b2=lambda n:struct.pack('<H',n)+struct.pack('>H',n)
prog=open(binf,'rb').read(); prog+=b'\0'*(-len(prog)%2048)
ip=bytearray(32768); h=b'SEGA SEGAKATANA '+b'SEGA ENTERPRISES'+b'0000 '+b'GD-ROM'+(num+'  ').encode()[:5]+b'JUE     '+b'E000'+b'010 '
h=h.ljust(64,b' ')[:64]; h+=b'BENCH-DC1 '+b'V1.000'+b'19990909'+b'        '+b'1ST_READ.BIN    '+b'TEST            '+b'DREAMCAST BENCHMARK'.ljust(128)
ip[:len(h)]=h; ip[0x300:0x30c]=bytes.fromhex('01d02b4009000900')+struct.pack('<I',0x8c010000)  # mov.l @(8),r0; jmp @r0; nop; nop
def rec(name,lba,size,d): 
    r=bytes([33+len(name)+(1-len(name)%2),0])+be(lba)+be(size)+bytes([99,9,9,0,0,0,0,2 if d else 0,0,0])+b2(1)+bytes([len(name)])+name; return r+b'\0'*(r[0]-len(r))
root=L+20; f=L+21
pvd=b'\x01CD001\x01\0'+b' '*32+b'CUBE'.ljust(32)+b'\0'*8+be(L+21+len(prog)//2048)+b'\0'*32+b2(1)+b2(1)+b2(2048)+be(10)+struct.pack('<IIII',L+19,0,0,0)+rec(b'\0',root,2048,1)
pvd=pvd.ljust(2048,b'\0'); term=(b'\xffCD001\x01').ljust(2048,b'\0')
pt=(b'\1\0'+struct.pack('<IH',root,1)+b'\0\0').ljust(2048,b'\0')
dr=(rec(b'\0',root,2048,1)+rec(b'\1',root,2048,1)+rec(b'1ST_READ.BIN;1',f,len(prog),0)).ljust(2048,b'\0')
iso=bytes(ip)+pvd+term+b'\0'*2048+pt+dr+prog; iso+=b'\0'*(2048*300-len(iso))
os.makedirs(out,exist_ok=True); w=lambda n,d:open(os.path.join(out,n),'wb').write(d)
w('track01.bin',b'\0'*2048*300); w('track02.raw',b'\0'*2352*300); w('track03.bin',iso)
w(os.path.basename(out)+'.gdi',('3\n1 0 4 2048 track01.bin 0\n2 450 0 2352 track02.raw 0\n3 45000 4 2048 track03.bin 0\n').encode())
