#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIME] : needs sdcc, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Sord M5 Benchmark.bin}"); shift || true
CODE=0x2200 RAM=0x7000 CLK=3579545 FLAGS="-DSMALLROM" SMALL=1 SLOWER= . $([ -d common ] && echo common || echo ../common)/tbuild.sh
