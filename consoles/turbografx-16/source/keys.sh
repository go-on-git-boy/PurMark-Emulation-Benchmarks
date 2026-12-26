# keys.sh SCENE(f r c b) : the background key pictures (512x256, 128 and 8 points more around) and how the lines move, 600 steps
m() { python3 -c "print(hex(sum(1<<int(i) for i in '$*'.split())))"; }; D=dcr/dcr; K=/tmp/k; S=${SS:-4}; export PLAIN=1 WIDE=128 TALL=8 NOSHAKE=1
# frames
case $1 in
f) LOOP=3 LOOPB=12 FIXT=5 $D 0 270 534 6 512 256 $S $(m 1 2 3 4 12 13):0:0 > $K/f; DEPTH=$K/f.depth REF=5 LINES=$K/f.lines $D 0 0 599 1000 512 256 1 0 >/dev/null;;
r) LOOP=1 FIXT=5 $D 1 20 38 2 512 256 $S $(m 1 2 13):0:0 > $K/r; DEPTH=$K/r.depth REF=5 LINES=$K/r.lines $D 1 0 599 1000 512 256 1 0 >/dev/null;;
c) DEPTH=$K/c.depth REF=0 $D 2 5 595 10 512 256 $S $(m 1 4 13 14 15) > $K/c; DEPTH=$K/c.depth REF=0 LINES=$K/c.lines $D 2 0 599 1000 512 256 1 0 >/dev/null;;
b) DEPTH=$K/b.depth REF=0 $D 3 5 595 10 512 256 $S $(m 1 2 22 11 3 19 4 20 21 7 13 12 17 14 18) > $K/b; DEPTH=$K/b.depth REF=0 $D 3 5 595 10 512 256 $S $(m 1 2 22 11 3 19 4 20 21 7 13 12 17 18) > $K/bn; DEPTH=$K/b.depth REF=0 LINES=$K/b.lines $D 3 0 599 1000 512 256 1 0 >/dev/null;;
esac
