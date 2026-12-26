# all.sh : everything from the Dreamcast source to the pictures
K=/tmp/k; mkdir -p $K; export -n PLAIN
python3 depth.py; for s in f r c b; do bash keys.sh $s; done; python3 scroll.py; python3 hold.py
export PLAIN=1; NOTEXT=1 dcr/dcr 4 0 239 20 256 240 4 > $K/t0; NOTEXT=1 dcr/dcr 5 0 190 10 256 240 4 > $K/e0
./snap 12 256 240 60 < $K/t0 >$K/t1; ./snap 20 256 240 40 < $K/e0 >$K/e1; python3 pages.py
