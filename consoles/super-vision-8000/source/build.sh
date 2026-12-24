#!/bin/bash
# build.sh : makes "../Super Vision 8000 Benchmark.bin". Needs sdcc 4.2 (sdasz80, sdldz80; Ubuntu 24.04: package sdcc) and python3
set -e; cd "$(dirname "$0")"; W=$(mktemp -d); O=$(cd ..; pwd); cp *.s *.py $W/; cd $W
python3 gen.py; sdasz80 -plosgff main.rel main.s; sdldz80 -n -i -m main.ihx main.rel
python3 pack.py main.ihx "$O/Super Vision 8000 Benchmark.bin"; [ -n "$MAP" ] && cp main.map main.lst $O/; cd /; rm -rf $W
