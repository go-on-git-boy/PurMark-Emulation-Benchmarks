#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : the Fujitsu FM-7
cd "$(dirname "$0")"; B=common09/build09.sh; [ -f $B ] || B=../common09/build09.sh; . $B
