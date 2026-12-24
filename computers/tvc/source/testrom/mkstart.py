# mkstart.py FOLDER : our own small start program for tests, in place of the system's. It waits for the program in the memory and starts it at 6659, as PRINT USR(6659) does
import sys,os
loop=bytes.fromhex("3E90D302 3A031A FEF3 20F9 0100000B78B120FB C3031A".replace(" ",""))
code=bytes.fromhex("F33E80D302 210001 1100BF 014000 EDB0 C300BF".replace(" ",""))
r=bytearray(8192); r[:len(code)]=code; r[256:256+len(loop)]=loop
z=os.path.join(sys.argv[1],"tvc64"); os.makedirs(z,exist_ok=True); open(z+"/tvc12_d4.64k","wb").write(r)
for n in ("tvc12_d3.64k","tvc12_d7.64k"): open(z+"/"+n,"wb").write(bytes(8192))
