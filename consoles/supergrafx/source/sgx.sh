# sgx.sh : the SuperGrafx version, after all.sh, tiles.sh and objs.sh. Its second picture chip has room for twice as many tiles and figures
export DS=0 PK=2 MU=60 K=/tmp/k; mkdir -p $K/g; export SUB=g/
NAME=SUPERGRAFX python3 pages.py
e() { MASK=$K/$1.mask ./bg $K/g/${1^^} $2 512 256 $3 $4 $5 < $K/x/$1; }
e f 45 6 ${LF:-1100} 1; e r 10 99 ${LR:-300} 1; SKY=2 EC=250 EY=3 e c 60 6 ${LC:-1450} 0; SKY=3 e b 60 5 ${LB:-3550} 0
./bg $K/g/T 12 256 240 1 150 0 < $K/g/t; ./bg $K/g/E 20 256 240 3 150 0 14 < $K/g/e
(python3 spr.py f ${SF:-13} & python3 spr.py r ${SR:-7} & python3 spr.py c ${SC:-7} & python3 spr.py b ${SB:-9} & wait) | cut -c1-140
mkdir -p outg; SGX=1 python3 enc.py outg
