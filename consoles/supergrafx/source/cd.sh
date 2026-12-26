# cd.sh : the disc's version, after all.sh, tiles.sh, objs.sh and spr.py. Only title and result page differ, and the dust
export K=/tmp/k; mkdir -p $K/cd outc
NAME=TURBOGRAFX-CD VER=2 SUB=cd/ python3 pages.py
MU=60 PK=2 DS=0 ./bg $K/cd/T 12 256 240 1 150 0 < $K/cd/t; MU=60 PK=2 DS=0 ./bg $K/cd/E 20 256 240 3 150 0 14 < $K/cd/e
CD=1 python3 enc.py outc
