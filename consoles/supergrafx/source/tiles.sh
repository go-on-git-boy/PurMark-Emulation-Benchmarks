# tiles.sh : all backgrounds: clean pixel art (clean), then tiles, palettes and maps (bg)
export DS=0 PK=${PK:-2} MU=${MU:-60}; K=/tmp/k; mkdir -p $K/x
e() { ./snap $2 512 256 $7 < $K/${6:-$1} > $K/x/$1; MASK=$K/$1.mask ./bg $K/${1^^} $2 512 256 $3 $4 $5 < $K/x/$1; }
e f 45 3 ${LF:-1250} 1 f 48; e r 10 99 ${LR:-700} 1 r 40; SKY=2 EC=250 EY=3 e c 60 2 ${LC:-1500} 0 c 56; SKY=3 e b 60 1 ${LB:-3900} 0 b2 72
MU=60 ./bg $K/T 12 256 240 1 150 0 < $K/t; ./bg $K/E 20 256 240 3 150 0 14 < $K/e
