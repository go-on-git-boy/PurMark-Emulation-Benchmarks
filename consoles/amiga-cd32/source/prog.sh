# prog.sh OUT [flags] : the program BENCH
set -e; O=$1; shift; G="m68k-linux-gnu-gcc -m68020 -msoft-float -ffreestanding -fno-builtin -fno-tree-loop-distribute-patterns -fomit-frame-pointer -w -Io/a -I."
D=$(mktemp -d); $G -O2 "$@" -c game.c -o $D/game.o; $G -c start.s -o $D/start.o
A=$(grep -E "define (LAND|land_steps|LAND_C) " o/a/assets.h | sed -E 's/#define ([A-Za-z_]+) .*\+([0-9]+)\).*/\1=\2/'); eval "$(echo "$A")"
$G -Wa,--defsym,OFF_L=$((LAND+65536)),--defsym,OFF_S=$land_steps,--defsym,OFF_C=$LAND_C -c draw.s -o $D/draw.o
printf '\t.section .assets,"a"\n\t.incbin "o/a/assets.bin"\n' > $D/as.s; $G -c $D/as.s -o $D/as.o
m68k-linux-gnu-ld -T game.ld $D/start.o $D/game.o $D/draw.o $D/as.o $(m68k-linux-gnu-gcc -m68020 -print-libgcc-file-name) -o $D/g.elf 2>&1 | grep -v "GNU-stack\|NOTE" || true
m68k-linux-gnu-objcopy -O binary -j .text $D/g.elf $D/g.bin; m68k-linux-gnu-nm $D/g.elf | grep -E "__bss_end|_end_image";
python3 -c "
import struct; b=open('$D/g.bin','rb').read(); b+=bytes(-len(b)%4); n=len(b)//4
open('$O','wb').write(struct.pack('>8I',0x3F3,0,1,0,0,n|0x40000000,0x3E9,n)+b+struct.pack('>I',0x3F2))"
rm -rf $D
