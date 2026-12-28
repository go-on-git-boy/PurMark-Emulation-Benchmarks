#!/bin/bash
# build_vsmile.sh OUT.bin [-DPART=n] : needs gcc (only to read the C file), python3 with pycparser. Runs in the folder that make.py wrote
set -e; O=$1; shift; T=$(mktemp -d)
gcc -E -P -I. "-D__attribute__(x)=" "$@" console_vsmile.c -o $T/game.i
python3 -I unspcc.py $T/game.i $T/code.bin 0x2800
python3 -I -c "import sys; c=open(sys.argv[1],'rb').read(); a=open('assets.bin','rb').read(); assert len(c)<=0x20000; b=c+b'\xff'*(0x20000-len(c))+a; n=1<<20
while n<len(b): n*=2
assert n<=8<<20; open(sys.argv[2],'wb').write(b+b'\xff'*(n-len(b)))" $T/code.bin "$O"
rm -r $T
