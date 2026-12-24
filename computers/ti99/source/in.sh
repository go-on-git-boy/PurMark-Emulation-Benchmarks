cd /work; P=tms9900-; F="-O2 -std=gnu99 -fomit-frame-pointer -w -DCRV -DGCC4 "
for f in game lib tables; do ${P}gcc $F -c $f.c -o $f.o || exit 1; done
${P}as start.s -o start.o && ${P}as boot.s -o boot.o && ${P}ld -T ti.ld -Map map.txt start.o game.o lib.o tables.o $(${P}gcc -print-libgcc-file-name) -o p.elf && ${P}objcopy -O binary -j .text p.elf p.bin && ${P}ld -Ttext 0x6000 -e 0 boot.o -o b.elf && ${P}objcopy -O binary -j .text b.elf b.bin
