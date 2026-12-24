# port.py : the compiler takes the wrong half of the register after dividing bytes, so all such divisions go through two functions with 16 bits
import re
D="static u16 umod(u16,u16); static u16 udiv(u16,u16);\n"; F="static __attribute__((noinline)) u16 umod(u16 a,u16 b) { return a%b; } static __attribute__((noinline)) u16 udiv(u16 a,u16 b) { return a/b; }\n"
s=open("sim.h").read(); n=0
for a,b in (("rnd()%(FW-32)","umod(rnd(),FW-32)"),("rnd()%(FH-8)","umod(rnd(),FH-8)"),("(i%3)","umod(i,3)"),("(i%PER)","umod(i,PER)"),("i/PER","udiv(i,PER)"),("(u8)step%NFLY","(u8)umod((u8)step,NFLY)"),("(u8)step%nact","(u8)umod((u8)step,nact)")): assert a in s,a; s=s.replace(a,b)
open("sim.h","w").write(F+s)
s=open("game.c").read()
for a,b in (("(u8)(step*5)%NFIG","(u8)umod((u8)(step*5),NFIG)"),("(u8)step%NFLY","(u8)umod((u8)step,NFLY)")): assert a in s,a; s=s.replace(a,b)
open("game.c","w").write(s)
