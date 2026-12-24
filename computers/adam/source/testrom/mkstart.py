# mkstart.py FOLDER : our own small start files for tests, in place of the system's: switch to the cartridge and start it
import sys,os
o=os.path.join(sys.argv[1],"adam"); os.makedirs(o,exist_ok=True)
def w(n,size,b=b""): open(os.path.join(o,n),"wb").write(bytes(b).ljust(size,b"\0"))
s=bytearray(0x80); s[0:15]=bytes.fromhex("F3 21 20 00 11 00 C0 01 20 00 ED B0 C3 00 C0"); 
# runs from 0xC000 as long as the upper half is memory, so the switch and the jump lie in the lower half: OS7's place
b=bytes.fromhex("3E 03 D3 7F C3 80 00"); s[0x20:0x40]=b.ljust(32,b"\0")
w("alf @1 rev 57 e3d5.u8",8192,s)
q=bytearray(0x100); q[0:4]=bytes.fromhex("F3C38000"); q[0x66:0x69]=bytes([0xC3,0x21,0x80]); q[0x80:0x8C]=bytes.fromhex("31 00 7F 3E 0F D3 7F 2A 0A 80 E9 00"); w("os7.u2",8192,q)
for n in ("alf @2 rev 57 ae6a.u20","alf @3 rev 57 8534.u21"): w(n,8192)
w("eos 6 rev 57 08dd.u22",16384); w("wp_r80.rom",32768,s); w("master rev a 174b.u6",2048)
for n in ("keyboard.u2","printer.u2","tape rev a 8865.u24","adam disk u10 ad 31 rev a 09-27-84.u10"): w(n,2048)
