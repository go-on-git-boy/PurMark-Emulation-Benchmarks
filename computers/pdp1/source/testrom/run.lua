-- run.lua : presses "read in" after half a second and writes a picture at each time of T FILL = number: other contents in the memory before that
local n,p=0,1; local fill=os.getenv("FILL"); local T={}; for t in string.gmatch(os.getenv("T"),"%S+") do T[#T+1]=tonumber(t) end
emu.register_frame_done(function() local t=manager.machine.time:as_double(); n=n+1;
 if n==5 and fill then local sp=manager.machine.devices[":maincpu"].spaces["program"]; local r=tonumber(fill); for a=0,4095 do r=(r*1103515245+12345)&0x7fffffff; sp:write_u32(a,(r>>8)&0x3ffff) end end; local c=manager.machine.ioport.ports[":CSW"]
 if n==30 or n==60 then for a,b in pairs(c.fields) do if a=="control panel key" or a=="read in" then b:set_value(n==30 and 1 or 0) end end end
 if T[p] and t>=T[p] then for x,s in pairs(manager.machine.screens) do s:snapshot(string.format("%03d.png",p)) end; p=p+1 end end)
