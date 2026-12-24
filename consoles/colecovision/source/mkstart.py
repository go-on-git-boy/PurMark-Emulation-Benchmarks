# our own small start ROMs for testing, only what these consoles do before a cartridge starts
import sys
b=bytearray(8192); b[0:7]=bytes([0xF3,0x31,0xB9,0x73,0x2A,0x0A,0x80])  # di; ld sp,73B9; ld hl,(800A)
b[7]=0xE9                                                                # jp (hl)
b[0x66:0x69]=bytes([0xC3,0x21,0x80]); open('/tmp/sys/colecovision.rom','wb').write(b)
r=bytearray(2048)
def put(a,h): b_=bytes.fromhex(h); r[a-0xF800:a-0xF800+len(b_)]=b_
put(0xF808,"78 D8 A2 FF 9A A9 00 8D 03 10 A9 FF 8D 02 10 A9 04 8D 03 10 6C E8 BF")
put(0xFE77,"8D 02 10 60"); put(0xFF00,"6C FE BF"); put(0xFFFA,"00 FF 08 F8 00 FF"); open('/tmp/sys/bioscv.rom','wb').write(r)
