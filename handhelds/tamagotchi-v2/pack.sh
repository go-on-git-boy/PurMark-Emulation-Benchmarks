#!/bin/bash
# pack.sh CORE.so OUT : builds the game, runs it in the emulator core and makes run.mp4, look.png and side-by-side.jpg
set -e
H=$(cd "$(dirname "$0")"; pwd); C=$(realpath "$1"); mkdir -p "$2"; O=$(realpath "$2"); T=$(mktemp -d)
python3 "$H/build.py" "$O/Tamagotchi Benchmark.b"
gcc -O2 -w "$H/../../tools/run/host.c" -o "$T/host" -ldl
"$T/host" "$C" "$O/Tamagotchi Benchmark.b" "$T/r" 58 > "$T/log"
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 256x256 -r 60 -t 56 -i "$T/r.rgb" -f s16le -ar 44100 -ac 2 -t 56 -i "$T/r.pcm" -vf scale=768:768:flags=neighbor -c:v libx264 -crf 14 -pix_fmt yuv420p -c:a aac -b:a 128k -shortest "$O/run.mp4"
ffmpeg -v error -y -i "$O/run.mp4" -vf "scale=480:480:flags=neighbor,pad=640:480:80:0:color=0x606060" -an -c:v libx264 -crf 14 "$T/pad.mp4"
bash "${REFERENCE:-/mnt/project-files/shared-look/reference}/compare.sh" "$T/pad.mp4" "$O/side-by-side.jpg"
python3 - "$T/r.rgb" "$O/look.png" <<'P'
import sys,numpy as np
from PIL import Image
V=np.memmap(sys.argv[1],'u1','r').reshape(-1,256,256,3)
W=Image.new('RGB',(3*512+4*24,2*512+3*24),(128,128,128))
for n,i in enumerate((150,620,900,1950,2400,2850)): W.paste(Image.fromarray(np.asarray(V[i])).resize((512,512),Image.NEAREST),(24+(n%3)*536,24+(n//3)*536))
W.save(sys.argv[2])
P
echo "log lines from the core: $(grep -c TAMALIB "$T/log" || true)"; rm -rf "$T"
