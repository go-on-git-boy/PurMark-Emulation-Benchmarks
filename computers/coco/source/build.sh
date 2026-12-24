#!/bin/bash
# build.sh [OUT] [-DDRAGON] [-DPART=n] [-DTIMES] : the Tandy Color Computer, with -DDRAGON the Dragon
cd "$(dirname "$0")"; B=common09/build09.sh; [ -f $B ] || B=../common09/build09.sh; . $B
