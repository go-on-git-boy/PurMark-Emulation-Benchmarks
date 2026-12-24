# mame.py GAME.neo aes.zip OUTDIR : the same files as MAME wants them: a list of software with only this game in it, and its chips.
# Then: mame aes -bios asia -hashpath OUTDIR -rompath OUTDIR -cart1 benchmark
import sys,os,struct,zipfile,zlib,hashlib
d=open(sys.argv[1],"rb").read(); O=sys.argv[3]; os.makedirs(O+"/neogeo",exist_ok=True); s=struct.unpack("<6I",d[4:28]); at=4096; part=[]
for n in s: part.append(d[at:at+n]); at+=n
P,S,M,V,_,C=part; F={"bench.p1":P,"bench.s1":S,"bench.m1":M,"bench.v1":V,"bench.c1":C[::2],"bench.c2":C[1::2]}
with zipfile.ZipFile(O+"/neogeo/benchmark.zip","w") as z:
    for f,b in F.items(): z.writestr(f,b)
r=lambda f,x="",at=0:f'<rom {x} name="{f}" offset="{at}" size="{len(F[f])}" crc="{zlib.crc32(F[f]):08x}" sha1="{hashlib.sha1(F[f]).hexdigest()}"/>'
a=lambda n,k,*q,x="":f'<dataarea name="{n}" size="{k}" {x}>'+"".join(q)+'</dataarea>'
open(O+"/neogeo.xml","w").write('<?xml version="1.0"?><!DOCTYPE softwarelist SYSTEM "softwarelist.dtd"><softwarelist name="neogeo" description="own"><software name="benchmark"><description>Neo Geo Benchmark</description><year>2026</year><publisher>own</publisher><sharedfeat name="release" value="MVS,AES"/><sharedfeat name="compatibility" value="MVS,AES"/><part name="cart" interface="neo_cart">'
 +a("maincpu",len(P),r("bench.p1",'loadflag="load16_word_swap"'),x='width="16" endianness="big"')+a("fixed",len(S),r("bench.s1"))+a("audiocpu",len(M),r("bench.m1"))+a("ymsnd:adpcma",len(V),r("bench.v1"))+a("sprites",len(C),r("bench.c1",'loadflag="load16_byte"'),r("bench.c2",'loadflag="load16_byte"',1))+'</part></software></softwarelist>')
z=zipfile.ZipFile(sys.argv[2]); b=zipfile.ZipFile(O+"/aes.zip","w"); [b.writestr(n,z.read(n)) for n in z.namelist()]; b.close()
