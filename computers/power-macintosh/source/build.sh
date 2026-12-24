#!/bin/bash
# build.sh OUT [-DPART=n] : builds the disc OUT. Needs gcc-powerpc-linux-gnu, genisoimage, python3 with numpy and Pillow
set -e; O=$(realpath -m "${1:-$(dirname "$0")/../Power Macintosh Benchmark.iso}"); shift || true; T=$(mktemp -d); trap 'rm -rf $T' EXIT; cp "$(dirname "$0")"/*.{py,c,s,ld} $T/; cd $T
if [ -n "$KEEP" ] && [ -f "$KEEP/assets.bin" ]; then cp $KEEP/assets.* .; else python3 gen.py .; [ -z "$KEEP" ] || { mkdir -p $KEEP; cp assets.* $KEEP/; }; fi
G=powerpc-linux-gnu-; ${G}gcc -mcpu=750 -msoft-float -mno-altivec -O2 -ffreestanding -fno-pic -fno-pie -fno-stack-protector -fno-asynchronous-unwind-tables -G0 -fno-tree-loop-distribute-patterns -Wall -Wno-misleading-indentation -Wno-parentheses "$@" -c game.c -o game.o
${G}gcc -mcpu=750 -c start.s -o start.o; ${G}ld -T game.ld -nostdlib start.o game.o $(${G}gcc -msoft-float -print-libgcc-file-name) -o game.elf 2>&1 | grep -v RWX || true; ${G}strip game.elf; ${G}size game.elf | tail -1
mkdir -p d/ppc; cp game.elf d/BENCH.ELF; printf '<chrp-boot>\n<description>Power Macintosh Benchmark</description>\n<os-name>Power Macintosh Benchmark</os-name>\n<boot-script>boot cd:,\\bench.elf</boot-script>\n</chrp-boot>\n' > d/ppc/bootinfo.txt; cp d/ppc/bootinfo.txt d/ppc/OFBOOT.B
find d -exec touch -d @1766534400 {} +
echo -e 'OFBOOT.B Raw "????" "tbxi"\n* Raw "????" "????"' | sed 's/^OFBOOT.B/.b/' > map
# genisoimage writes the time of day into the disc: a fixed one, so that every build is the same file
echo '#define _GNU_SOURCE
#include <dlfcn.h>
#include <sys/stat.h>
#include <time.h>
#include <sys/time.h>
time_t time(time_t* t) { if (t) *t=1766534400; return 1766534400; }
int gettimeofday(struct timeval* t,void* z) { t->tv_sec=1766534400; t->tv_usec=0; return 0; }
#define S(n) int n(const char* p,struct stat64* s) { int r=((int(*)(const char*,struct stat64*))dlsym(RTLD_NEXT,#n))(p,s); s->st_atime=s->st_mtime=s->st_ctime=1766534400; return r; }
S(stat64) S(lstat64)' > clock.c; gcc -shared -fPIC -w -o clock.so clock.c -ldl
LD_PRELOAD=$PWD/clock.so TZ=UTC genisoimage -quiet -V PPCBENCH -J -hfs -part -map map -hfs-bless d/ppc -hfs-volid PPCBENCH -no-desktop -appid "" -p "" -publisher "" -o out.iso d
# genisoimage leaves rubbish from memory in the first block here: zeros instead
dd if=/dev/zero of=out.iso bs=1 seek=8 count=24 conv=notrunc status=none; cp out.iso "$O"
