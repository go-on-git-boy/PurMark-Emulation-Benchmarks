# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: one that waits until the emulator puts the program into the memory
import sys,os
m=bytearray(b"\xea"*8192); m[0x1F00:0x1F05]=bytes([0x78,0xD8,0x4C,0x02,0xFF]); m[0x1FFA:]=bytes([0,0xFF]*3)
for d,a,b in (("orao","bas12.ic5","crt12.ic6"),("orao103","bas13.ic5","crt13.ic6")):
    d=sys.argv[1]+"/"+d; os.makedirs(d,exist_ok=True); open(d+"/"+a,"wb").write(bytes(8192)); open(d+"/"+b,"wb").write(m)
