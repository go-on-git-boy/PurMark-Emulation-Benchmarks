-- times.lua : MAP = file with the addresses: prints when each scene and each page begins
dofile(os.getenv("RUN")); local A={}; for l in io.lines(os.getenv("MAP")) do local a,n=l:match("(%d+) (%S+)"); A[n]=tonumber(a,8) end
local lk,ls=nil,0; local on=false; local T0
emu.register_frame_done(function() local d=manager.machine.devices[":maincpu"]; local sp=d.spaces["program"]; local t=manager.machine.time:as_double(); if not on then if sp:read_u32(4)~=0 and sp:read_u32(4094)==0 and d.state.PC.value>0 and d.state.PC.value<4080 then on=true; print("title",t) end return end
 local r=function(n) return sp:read_u32(A[n]) end; local k,s,i=r("v.k"),r("v.step"),r("v.main_..i0")
 if s==1 and ls~=1 then print("first step of",k,t) end; if k~=lk then print("scene",k,t); lk=k end; ls=s end)
