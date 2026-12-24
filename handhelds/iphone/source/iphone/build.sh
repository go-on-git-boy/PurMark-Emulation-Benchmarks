#!/bin/bash
# build.sh OUT.ipa [-DPART=n, -DTIME] : needs clang (18 used) and a linker for the iPhone (cctools-port, LD= and NM= say where)
set -e; D=$(cd "$(dirname "$0")"; pwd); OUT=$(realpath -m "$1"); shift; B=$(mktemp -d); LD=${LD:-arm-apple-darwin11-ld}; NM=${NM:-arm-apple-darwin11-nm}; X=; [ -f "$D/expect.h" ] && X="-include $D/expect.h"
F="-target armv6-apple-ios2.0 -marm -mfpu=vfp -mfloat-abi=softfp -O2 -fno-stack-protector -ffast-math -fno-math-errno -fno-builtin-sincosf -isystem $D/inc -Wno-everything -DHOT="
clang $F $X "$@" -fobjc-runtime=ios-2.0 -c "$D/main.m" -o $B/main.o; clang $F -c "$D/divide.c" -o $B/divide.o; clang -target armv6-apple-ios2.0 -c "$D/start.s" -o $B/start.o
L=$(python3 "$D/stubs.py" $B clang $LD $NM $B/main.o $B/divide.o $B/start.o); A=$B/Payload/Benchmark.app; mkdir -p $A
$LD -arch armv6 -ios_version_min 2.0 -e start -no_pie -bind_at_load -no_uuid -no_function_starts -no_data_in_code_info -no_source_version -o $A/Benchmark $B/start.o $B/main.o $B/divide.o $L -dead_strip
cp "$D/Info.plist" $A/; python3 "$D/pack.py" $B/Payload "$OUT"
