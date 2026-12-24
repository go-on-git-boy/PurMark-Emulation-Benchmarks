# mkstart.py FOLDER : our own small start program for tests, in place of the system's (rom31.z5). It only does what the system does with a disk: read the first sector of track 4 to 0x8000, look for BOOT and jump to 0x8009
import sys,os
def b(s): return bytes.fromhex(s.replace(" ",""))
code=b("F3 3E01 D3FB 310090 3E04 D3E3 3E1B D3E0 0614 10FE DBE0 0F 38FB 3E01 D3E2 210080 3E80 D3E0 0614 10FE")
code+=b("DBE0 CB4F 2005 0F 38F7 1806 DBE3 77 23 18EF")
code+=b("3A0081 E65F FE42 20FE C30980")
r=bytearray(32768); r[:len(code)]=code; o=os.path.join(sys.argv[1],"samcoupe"); os.makedirs(o,exist_ok=True); open(o+"/rom31.z5","wb").write(r)
