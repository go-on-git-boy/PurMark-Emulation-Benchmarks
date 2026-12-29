#!/bin/bash
# build.sh [FOLDER] [ADF] : builds the disc and the start ROM into FOLDER (standard: the folder above) from the disk of the Amiga 500 benchmark. Needs gcc-m68k-linux-gnu, genisoimage, python3
set -e; H=$(realpath "$(dirname "$0")"); F=$(realpath -m "${1:-$H/..}"); A=$(realpath "${2:-$H/../../../../computers/amiga/Amiga Benchmark.adf}"); W=$(mktemp -d); trap 'rm -rf $W' EXIT; cp "$H"/* $W/; cd $W; mkdir -p o d "$F/cdtv"
bash mkrom.sh; cp o/kick34005.A500 "$F/cdtv/"
python3 - "$A" "$F/Amiga CDTV Benchmark" <<'P'
import os,subprocess,sys
a,out=sys.argv[1:3]; b=open(a,"rb").read(); assert b[1024:1028]==bytes.fromhex("46fc2700"),"not the disk of the benchmark"
# the program lies on the disk from byte 1024 on; as many sectors of it as aren't empty
b=b[1024:]; n=len(b.rstrip(b"\0")); open("d/BENCH","wb").write(b[:(n+511)//512*512])
for p in ("d/BENCH","d"): os.utime(p,(1766534400,)*2)
subprocess.run(["genisoimage","-quiet","-V","CDTVBENCH","-sysid","CDTV","-appid","","-p","","-publisher","","-o",out+".iso","d"],check=True,env={**os.environ,"SOURCE_DATE_EPOCH":"1766534400","TZ":"UTC"})
f=open(out+".iso","r+b")
for k in range(4): f.seek(0x8000+813+k*17); f.write((b"2025122400000000" if k<2 else b"0"*16)+b"\0")
f.seek(0x8000+574); f.write(b" "*128); f.close()
open(out+".cue","w").write('FILE "%s.iso" BINARY\n  TRACK 01 MODE1/2048\n    INDEX 01 00:00:00\n'%os.path.basename(out))
P
