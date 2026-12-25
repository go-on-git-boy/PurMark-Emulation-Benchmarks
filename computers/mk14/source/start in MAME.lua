-- sets the picture card (letters above, picture below) and puts the program into the memory of the MK14. MAME has to be started in the folder with the file
if MK14_READY then return end
MK14_READY=true
manager.machine.ioport.ports[":CFG_VDU"].fields["Video Mode"].user_value=0x20
local f=assert(io.open("mk14-benchmark.bin","rb"),"mk14-benchmark.bin is not in this folder"); local b=f:read("a"); f:close()
local m=manager.machine.devices[":maincpu"].spaces["program"]
for i=1,#b do local a=0x1FF+i
	if a<0x7FF or a>=0x880 and a<0x900 or a>=0xB00 and a<0xC00 or a>=0xF00 then m:write_u8(a,b:byte(i)) end end
m:write_u8(0x7FF,0x5A) -- the program waits for this
