#!/bin/bash
# compare.sh VIDEO [VIDEO2] OUT.jpg : a console's run beside the Dreamcast master, every 2 seconds. The video starts with the title page; two parts are joined (25 seconds each). Needs ffmpeg and ImageMagick
D=$(cd "$(dirname "$0")"; pwd); T=$(mktemp -d); OUT=${!#}; tar xzf "$D/dreamcast-stills.tgz" -C "$T"; k=0
for V in "${@:1:$#-1}"; do ffmpeg -v error -i "$V" -vf "fps=1:start_time=0:round=down,scale=640:480" "$T/v$k-%03d.png"; for f in "$T"/v$k-*.png; do n=${f##*-}; n=$((10#${n%.png}-1+k*25)); mv "$f" "$T/own-$(printf %02d $n).png"; done; k=$((k+1)); done
L=(); for t in $(seq 1 2 49); do t=$(printf %02d $t); [ -f "$T/own-$t.png" ] && [ -f "$T/dreamcast-$t.png" ] && L+=(-label "Dreamcast $t s" "$T/dreamcast-$t.png" -label "this one $t s" "$T/own-$t.png"); done
montage "${L[@]}" -resize 320x240 -tile 6x -geometry +3+3 -quality 88 "$OUT"; rm -r "$T"
