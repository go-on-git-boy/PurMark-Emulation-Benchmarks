# objs.sh SCENE : pictures for the things: whole (with who owns every point) and without the things, by turns; and the places of all things
m() { python3 -c "print(hex(sum(1<<int(i) for i in '$*'.split())))"; }; D=dcr/dcr; K=/tmp/k; export OWNMAP=1 PLAIN=1
case $1 in f) p=0 q=5 b="1 2 3 4 12 13" t="5 22 11";; r) p=1 q=4 b="1 2 13" t="3 4 22 11 14";; c) p=2 q=3 b="1 4 13 14 15" t="2 3";; b) p=3 q=5 b="1 2 22 11 3 19 4 20 21 7 13 12 17 14 18" t="5 6";; esac
[ $1 = b ] && export NOSHAKE=1
HOOK=$K/$1.hook $D $p 0 599 $q 256 240 4 $(m $b $t) $(m $b)$([ $1 = c ] || [ $1 = b ] || echo :0:0) | ./snap $(python3 -c "print(2*(599//$q+1))") 256 240 60 > $K/$1.obj
