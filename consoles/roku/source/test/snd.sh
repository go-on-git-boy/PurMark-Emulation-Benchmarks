# snd.sh SECONDS OUT.wav : a run with the sound recorded through its own pulseaudio
export XDG_RUNTIME_DIR=/tmp/pulse-rk HOME_=$HOME; mkdir -p $XDG_RUNTIME_DIR; chmod 700 $XDG_RUNTIME_DIR
pulseaudio -n --daemonize=no --exit-idle-time=-1 --load="module-native-protocol-unix" --load="module-null-sink sink_name=n" >/tmp/pa.log 2>&1 & P=$!; sleep 1.5
parec -d n.monitor --rate=22050 --channels=1 --format=s16le --file-format=wav $2 & R=$!
FULL=1 node ~/w/rk/test/run.js "$HOME/w/rk/Roku Benchmark.zip" $1 /tmp/o/rs "$3" | tail -2; kill $R; kill $P
