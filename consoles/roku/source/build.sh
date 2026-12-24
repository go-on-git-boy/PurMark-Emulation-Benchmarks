#!/bin/bash
# build.sh : makes "../Roku Benchmark.zip". Needs python3 with Pillow
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); python3 -B gen.py "$T"; cp manifest "$T"/; sed "s/CHECKNUM/$(cat check.txt)/" main.brs > "$T/source/main.brs"
python3 -B - "$T" "../Roku Benchmark.zip" <<'P'
import sys,os,zipfile
z=zipfile.ZipFile(sys.argv[2],"w",zipfile.ZIP_DEFLATED,compresslevel=9)
for d,_,f in sorted(os.walk(sys.argv[1])):
    for n in sorted(f): p=os.path.join(d,n); i=zipfile.ZipInfo(os.path.relpath(p,sys.argv[1]),(1980,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,open(p,"rb").read())
P
rm -r "$T"
