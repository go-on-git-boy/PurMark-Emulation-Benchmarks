#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs cc65, python3
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Microtan 65 Benchmark.m65}"); shift || true; C=common65; [ -d common65 ] || C=../common65
HIGH=60 . $C/build65.sh
