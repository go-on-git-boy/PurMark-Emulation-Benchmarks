#!/bin/bash
# run.sh NAME FOLDER [FILL] : a whole run in MAME with a picture every second -> /tmp/o/NAME-n.png. FILL=1: other contents in the memory before the start (not in the clock and the head of the picture list, they are in use already). MAME=emulator
n=$1; d=$(realpath "$2"); W=$(mktemp -d); mkdir -p /tmp/o; rm -f /tmp/o/$n-*.png; cp "$d"/*.bin "$d"/*.lua "$d"/*.zip $W; cd $W
cat > r.lua <<L
if GOING then return end
GOING=true
local s=manager.machine.screens[":screen"]; local m=manager.machine.devices[":maincpu"].spaces["iomem"]; local i=1; local f=0
emu.register_frame_done(function() f=f+1; if f==5 and "$3"~="" then local r=12345; for a=0,0xFDFF do if a~=0x118 and a~=0x110 then r=(r*1103515245+12345)&0x7fffffff; m:write_u16(0x10000+a,a>=0xA000 and a<0xA002 and 0 or r>>12&0xFFFF) end end end
 if manager.machine.time:as_double()>=i then s:snapshot(string.format("$n-%02d.png",i)); i=i+1 end end)
dofile("start in MAME.lua")
L
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy ${MAME:-/usr/games/mame} alto2 -rompath . -skip_gameinfo -video none -sound none -nothrottle -seconds_to_run 52 -snapshot_directory /tmp/o -cfg_directory $W -nvram_directory $W -autoboot_script r.lua -autoboot_delay 0 > log 2>&1; echo "$n exit $?, $(ls /tmp/o/$n-*.png | wc -l) pictures"; grep -i "error" log | head -3; rm -rf $W
