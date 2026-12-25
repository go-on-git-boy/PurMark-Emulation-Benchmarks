#!/bin/bash
# tune.sh [SECONDS] [more flags for make.py] : builds with -DTIMES, runs in MAME and prints the longest step of each scene and the check number. MAME=emulator, ROMS=folder with alto2_cpu.zip
D=$(cd "$(dirname "$0")/.."; pwd); W=$(mktemp -d); s=${1:-52}; shift; MAP=$W/map python3 $D/make.py $W/a.bin -DTIMES "$@" | tail -2; cd $W
a() { echo 0x1$(grep "_$1\$" map | cut -c5-8); }
cat > t.lua <<L
if GOING then return end
GOING=true
local sp=manager.machine.devices[":maincpu"].spaces["iomem"]; local h=io.open("$W/a.bin","rb"):read("a"); local n=0
emu.register_frame_done(function() n=n+1; if n==10 then for a=0,#h//2-1 do sp:write_u16(0x1A000+a,h:byte(a*2+1)*256+h:byte(a*2+2)) end end
 if n>10 and manager.machine.time:as_double()>$s-0.2 and h then h=nil; local r=function(a) return sp:read_u16(a) end; print(string.format("GOT %d %d %d %d %04X%04X",r($(a most)),r($(a most)+1),r($(a most)+2),r($(a most)+3),r($(a ch)),r($(a ck)))) end end)
L
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy ${MAME:-/usr/games/mame} alto2 -rompath ${ROMS:-/tmp/alto/roms} -video none -sound none -nothrottle -seconds_to_run $s -skip_gameinfo -cfg_directory $W -nvram_directory $W -autoboot_script t.lua -autoboot_delay 0 2>&1 | grep GOT; rm -rf $W
