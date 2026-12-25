#!/bin/bash
# run.sh NAME FOLDER [SECONDS] [FILL]: a run in MAME with a picture every second -> /tmp/o/NAME-n.png. FILL=1: other contents in the memory before the start. MAME=emulator
n=$1; d=$(realpath "$2"); W=$(mktemp -d); mkdir -p /tmp/o; rm -f /tmp/o/$n-*.png; cp "$d"/*.bin "$d"/*.lua "$d"/*.zip $W; cd $W
cat > r.lua <<L
if GOING then return end
GOING=true
if "$4"~="" then local m=manager.machine.devices[":maincpu"].spaces["program"]; local r=12345; for a=0x200,0xFFF do r=(r*1103515245+12345)&0x7fffffff; if a~=0x7FF and (a<0x800 or a>=0x880 and a<0x900 or a>=0xB00 and a<0xC00 or a>=0xF00) then m:write_u8(a,r>>12&255) end end end
dofile("start in MAME.lua")
local s=manager.machine.screens[":screen"]; local i=1; local m=manager.machine.devices[":maincpu"].spaces["program"]; local lt,lc=0,0
emu.register_frame_done(function()
 local t=manager.machine.time:as_double()
 if t>=i then s:snapshot(string.format("$n-%02d.png",i)); i=i+1 end
 for q=0,3 do if not MK then MK={} end; if not MK[q] and m:read_u8(0x251+q*16)==62 then MK[q]=t; print("scene",q,t) end end
 if not MK[4] and m:read_u8(0x2CE)~=32 then MK[4]=t; print("end",t); local c="" for a=0x2C7,0x2CE do c=c..string.char(m:read_u8(a)<32 and m:read_u8(a)+64 or m:read_u8(a)) end print("check",c) end
end)
L
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy ${MAME:-/usr/games/mame} mk14vdu -rompath . -skip_gameinfo -video none -sound none -nothrottle -seconds_to_run ${3:-54} -snapshot_directory /tmp/o -cfg_directory $W -nvram_directory $W -autoboot_script r.lua -autoboot_delay 0 > log 2>&1; echo "$n exit $?, $(ls /tmp/o/$n-*.png | wc -l) pictures"; grep -iE "error|scene|end|check" log | grep -v WRONG | head -12; rm -rf $W
