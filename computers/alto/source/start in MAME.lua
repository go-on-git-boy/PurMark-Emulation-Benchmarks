-- puts the program into the memory of the Alto after a third of a second. MAME has to be started in the folder with the file
if ALTO_READY then return end
ALTO_READY=true
local n=0
emu.register_frame_done(function() n=n+1; if n==10 then
	local f=assert(io.open("xerox-alto-benchmark.bin","rb"),"xerox-alto-benchmark.bin is not in this folder"); local b=f:read("a"); f:close()
	local m=manager.machine.devices[":maincpu"].spaces["iomem"]
	for a=0,#b//2-1 do m:write_u16(0x1A000+a,b:byte(a*2+1)*256+b:byte(a*2+2)) end
end end)
