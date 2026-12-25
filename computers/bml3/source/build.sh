#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : the Hitachi Basic Master Level 3
cd "$(dirname "$0")"; B=common09/build09.sh; [ -f $B ] || B=../common09/build09.sh; DPAGE=44; . $B
