#!/bin/bash
# build.sh vsm OUT.bin [-DPART=n] : needs gcc (only to read the C file), python3 with Pillow, numpy and pycparser. BOOT=file.zip also makes the start file
set -e; Y=$1; O=$(realpath -m "$2"); shift 2; cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p $B; for f in ./* $([ -f tile.c ] || echo ../*.py ../*.c ../*.h); do [ -f "$f" ] && cp "$f" $B/; done; cd $B
[ -n "$KEEP" ] || python3 gen.py $Y
gcc -E -P "$@" tile.c > game.i
python3 unspcc.py game.i code.bin 0x2800; cat code.bin data.bin > "$O"
python3 -I -c "import sys; p=sys.argv[1]; b=open(p,'rb').read(); n=1<<20
while n<len(b): n*=2
open(p,'wb').write(b+b'\xff'*(n-len(b)))" "$O"
[ -z "$BOOT" ] || python3 -I -c "import sys,zipfile; z=zipfile.ZipFile(sys.argv[1],'w',zipfile.ZIP_DEFLATED); [z.writestr(zipfile.ZipInfo(n),b'\xff'*0x200000) for n in ('vsmile_v103.bin','vsmile_v102.bin','vsmile_v100.bin')]; z.close()" "$BOOT"
