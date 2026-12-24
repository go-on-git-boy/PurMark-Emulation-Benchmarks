# pack.py g.bin OUT : a cartridge of 16 KB with the packed program
import struct,sys,subprocess
d=open(sys.argv[1],"rb").read(); m=bytearray(65536); i=0; q=[]
while d[i]==0:
    n,a=struct.unpack(">HH",d[i+1:i+5]); assert not any(m[a:a+n]); m[a:a+n]=d[i+5:i+5+n]; i+=5+n
    if n: q.append([a,a+n])
q.sort(); r=[]
for a,b in q:
    if r and r[-1][1]==a: r[-1][1]=b
    else: r.append([a,b])
t=""; u=""
for k,(a,b) in enumerate(r):
    print("%04X-%04X"%(a,b)); assert b<=0x5E00 or a>=0xA000
    open(f"p{k}","wb").write(m[a:b]); print(subprocess.check_output(["./lz",f"p{k}",f"p{k}.lz"],text=True).strip())
    t+=f"\tFDB P{k}-$6000,${a:04X}\n"; u+=f"P{k}\tINCLUDEBIN p{k}.lz\n"
open("parts.s","w").write(t+"\tFDB 0\n"+u)
subprocess.run("lwasm -f raw -o cart.bin cart.s",shell=True,check=True)
c=open("cart.bin","rb").read(); print(len(c),"of 16128"); assert len(c)<=16128
open(sys.argv[2],"wb").write(c+bytes(16384-len(c)))
