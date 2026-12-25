#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs cc65, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Apple I Benchmark.snp}"); shift || true; C=common65; [ -d common65 ] || C=../common65
HIGH=44 . $C/build65.sh
