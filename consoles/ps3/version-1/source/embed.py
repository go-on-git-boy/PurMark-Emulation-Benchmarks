# embed.py SPU.ELF > spu.h : the small processors' program as numbers inside the game
import sys,struct
d=open(sys.argv[1],'rb').read(); sh,=struct.unpack('>I',d[32:36]); n,=struct.unpack('>H',d[48:50]); S=[struct.unpack('>10I',d[sh+i*40:sh+i*40+40]) for i in range(n)]
for s in S:
    if s[1]==2: names=d[S[s[6]][4]:]; sy={names[a:names.index(0,a)].decode():v for a,v,z,i,o,h in struct.iter_unpack('>IIIBBH',d[s[4]:s[4]+s[5]])}
m=bytearray(sy['fill']-0x100)
for s in S:
    if s[1]==1 and s[2]&2 and s[5]: m[s[3]-0x100:s[3]-0x100+s[5]]=d[s[4]:s[4]+s[5]]
print(f"/* made by embed.py */\nenum {{ SPUBEGIN={sy['begin']},SPUFILL={sy['fill']},SPULAST={sy['last']} }};\nstatic const U8 spucode[]={{"+','.join(map(str,m))+'};')
