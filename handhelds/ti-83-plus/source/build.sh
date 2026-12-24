#!/bin/bash
# build.sh OUT : needs sdcc 4 and python3; works in a new directory under /tmp
set -e
D=$(cd "$(dirname "$0")"; pwd); O=$(realpath -m "$1"); W=$(mktemp -d)
python3 "$D/ti.py" ti83p "$W/g.c" 0D12924F; cp "$D/main.c" "$D/start83.s" "$W/"; cd "$W"
sdasz80 -o start.rel start83.s; sdcc -mz80 --opt-code-speed --max-allocs-per-node 3000 -c main.c 2>/dev/null; sdcc -mz80 -c glow.c
sdcc -mz80 --no-std-crt0 --code-loc 0x4010 --data-loc 0x8000 -Wl-b_LOW=0x200 -o g.ihx start.rel main.rel glow.rel; sdobjcopy -I ihex -O binary g.ihx g.bin
python3 "$D/mk.py" ti83p g.bin .; cp ti83p.zip "$O"
