# m68.sh : compiles for the 68000. Set H (folder), C (common), GEN, BASE, ADD (more files); leaves p.elf and p.bin in T
T=$(mktemp -d); trap 'rm -rf $T' EXIT; cd $T; cp $C/*.py .; python3 gen.py $GEN > data.c
[ -z "$CLOCK" ] || python3 -c "print(','.join(str(round($CLOCK/92.5/2**(n/12))) for n in range(52)))" > period.h
F="-m68000 -ffreestanding -fno-pic -fno-stack-protector -fno-asynchronous-unwind-tables -fomit-frame-pointer -fno-builtin -fno-peephole -fno-peephole2 -Wall -Wno-misleading-indentation -Wno-unused-variable -Wno-overflow -I. -I$H -I$C"; G=m68k-linux-gnu
$G-gcc $F -DGAME ${GO:--O2} "$@" -c $C/game.c -o game.o; for f in data.c $C/music.c $H/plat.c $ADD; do $G-gcc $F -Os -c $f -o $(basename $f .c).o; done; $G-gcc $F -O2 -c ${DRAW:-$C/draw4.c} -o draw.o; $G-as -m68000 --register-prefix-optional $H/start.s -o start.o; $G-as -m68000 $C/m68lib.s -o m68lib.o
echo 'SECTIONS { . = BASE; .all : { *(.start) *(.text*) *(.rodata*) *(.data*) . = ALIGN(4); } _bss_start = .; .bss : { *(.bss*) *(COMMON) . = ALIGN(4); } _bss_end = .; .stack : { *(.stack) } /DISCARD/ : { *(.note*) *(.eh_frame*) *(.comment) } }' > p.ld
$G-ld -q -T p.ld --defsym=BASE=$BASE -nostdlib --no-warn-rwx-segments -o p.elf start.o game.o draw.o music.o plat.o data.o m68lib.o $(for f in $ADD; do basename $f .c; done | sed 's/$/.o/'); $G-objcopy -O binary p.elf p.bin; $G-size p.elf
