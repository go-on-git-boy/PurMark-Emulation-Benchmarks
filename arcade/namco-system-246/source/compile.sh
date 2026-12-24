set -e; S=$PS2SDK
I="-D_IOP -fno-builtin -G0 -Os -Wall -Wno-parentheses -Wno-misleading-indentation -msoft-float -mno-explicit-relocs -I$S/iop/include -I$S/common/include -I."
printf '#include "irx.h"\n#include "thbase.h"\n#include "vblank.h"\n' > imports_.c; cat imports.lst >> imports_.c
mipsel-none-elf-gcc $I -c sound.c -o sound.o; mipsel-none-elf-gcc $I -fno-toplevel-reorder -c imports_.c -o imports_.o
mipsel-none-elf-gcc $I -T$S/iop/startup/linkfile -o sound.elf sound.o imports_.o -nostdlib -dc -r
mipsel-none-elf-strip --strip-unneeded --remove-section=.pdr --remove-section=.comment --remove-section=.mdebug.abi32 --remove-section=.gnu.attributes sound.elf
$S/bin/iopfixup --rb --irx1 --allow-zero-text -o sound.irx sound.elf; $S/bin/bin2c sound.irx snd.c sound_irx > /dev/null
$PS2DEV/dvp/bin/dvp-as vu.vsm -o vu.o
mips64r5900el-ps2-elf-gcc -D_EE -G0 -O2 -ffast-math -fsingle-precision-constant -Wall -Wno-unused-function -Wno-misleading-indentation -Wno-parentheses -Wno-unused-variable -Wno-unused-but-set-variable -I$S/ee/include -I$S/common/include -I. "$@" game.c snd.c vu.o -o game.elf -T$S/ee/startup/linkfile -L$S/ee/lib -Wl,-zmax-page-size=128 -s -lgraph -ldma -lpatches -lm

