# mkstart.py FOLDER : our own small start program for tests, in place of the system's (svi111.rom). It only does what the system does for a cartridge: switch it on and jump to it
import sys,os
c=bytes.fromhex("3E0FD3883EFED38C 3E07D3883E80D38C C30000".replace(" ","")) # register 7: port B is an output; register 15: the cartridge on; jp 0
b=bytes.fromhex("F3 21 20 00 11 00 F0 01 40 00 ED B0 C3 00 F0"); r=bytearray(32768); r[:len(b)]=b; r[32:32+len(c)]=c
for d in ("svi328","svi328n","svi318","svi318n"):
    os.makedirs(os.path.join(sys.argv[1],d),exist_ok=True)
    for n in ("svi111.rom","svi110.rom","svi100.rom"): open(os.path.join(sys.argv[1],d,n),"wb").write(r)
