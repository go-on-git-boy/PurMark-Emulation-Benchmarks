# mkstart.py FOLDER : our own small start program for tests, in place of the system's. It only does what the system does with a cartridge: look for EXOS_ROM in block 4 and call the address behind it with 1 in register C
import sys,os
code=bytes.fromhex("F3 3EFF D3B2 3100BF 3E04 D3B3 3A00C0 FE45 20FE 0E01 CD0AC0 18FE".replace(" ",""))
r=bytearray(32768); r[:len(code)]=code
for d,n in (("ep64","9256ds-0038_enter05-23-a.u2"),("ep128","9256ds-0019_enter08-45-a.u2")):
    o=os.path.join(sys.argv[1],d); os.makedirs(o,exist_ok=True); open(o+"/"+n,"wb").write(r)
