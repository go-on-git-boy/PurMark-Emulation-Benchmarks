set -e; S=$PS2SDK
I="-D_IOP -fno-builtin -G0 -Os -w -msoft-float -mno-explicit-relocs -I$S/iop/include -I$S/common/include -I."
printf '#include "irx.h"\n#include "loadcore.h"\n#include "thbase.h"\n#include "sifcmd.h"\n' > imports_.c; cat imports.lst >> imports_.c
mipsel-none-elf-gcc $I -DVOLUME=$VOLUME -c iop.c -o iop.o; mipsel-none-elf-gcc $I -fno-toplevel-reorder -c imports_.c -o imports_.o
mipsel-none-elf-gcc $I -T$S/iop/startup/linkfile -o iop.elf iop.o imports_.o -nostdlib -dc -r
mipsel-none-elf-strip --strip-unneeded --remove-section=.pdr --remove-section=.comment --remove-section=.mdebug.abi32 --remove-section=.gnu.attributes iop.elf
$S/bin/iopfixup --rb --irx1 --allow-zero-text -o sound.irx iop.elf; $S/bin/bin2c sound.irx snd.c sound_irx > /dev/null
mips64r5900el-ps2-elf-gcc -D_EE -G0 -O3 -ffast-math -funroll-loops -fsingle-precision-constant -fno-strict-aliasing -fwrapv -w "$@" -I$S/ee/include -I$S/common/include -I. main.c snd.c -o game.elf -T$S/ee/startup/linkfile -L$S/ee/lib -Wl,-zmax-page-size=128 -s -lgraph -ldma -lpatches -lm
