#!/bin/bash
# build.sh OUT : needs sdcc 4 and python3; works in a new directory under /tmp. BOOT=ti85.zip also writes the start file
set -e
D=$(cd "$(dirname "$0")"; pwd); O=$(realpath -m "$1"); [ -z "$BOOT" ] || BOOT=$(realpath -m "$BOOT"); W=$(mktemp -d)
python3 "$D/ti.py" ti85 "$W/g.c" 4496F2FA; cp "$D/main.c" "$D/start85.s" "$W/"; cd "$W"
sdasz80 -o start.rel start85.s; sdcc -mz80 --opt-code-speed --max-allocs-per-node 3000 -DTI85 -c main.c 2>/dev/null; sdcc -mz80 -c glow.c
sdcc -mz80 --no-std-crt0 --code-loc 0xA000 --data-loc 0xE000 -Wl-b_LOW=0x8000 -o g.ihx start.rel main.rel glow.rel; sdobjcopy -I ihex -O binary g.ihx g.bin
python3 "$D/mk.py" g.bin .; cp "TI-85 Benchmark.sav" "$O"; [ -z "$BOOT" ] || cp ti85.zip "$BOOT"
