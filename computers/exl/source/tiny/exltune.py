# exltune.py STEPS TICKS SECONDS : how many beats each step takes in MAME, and the number
import sys,subprocess as sp,os
from tiny import number
def run(steps,ticks,sec,out='/tmp/exl.bin'):
    n,_=number('EXL 100',steps); sp.run(['python3','t7000.py',','.join(map(str,steps)),','.join(map(str,ticks)),'%08X'%n,out],check=True)
    open('/tmp/et.lua','w').write('''if F then return end local n=0 local s=manager.machine.devices[":maincpu"].spaces.program local l=""
F=emu.add_machine_frame_notifier(function() n=n+1 local t="" for i=48,51 do t=t..string.format("%02X",s:read_u8(0xc200+i)) end
if t~=l then l=t local f="" for i=44,47 do f=f..s:read_u8(0xc200+i).."," end print("VT",n,t,f) end end)''')
    r=sp.run(f"/tmp/nixmame/bin/mame exl100 -cart {out} -rompath {os.path.expanduser('~/w/roms')} -cfg_directory /tmp/et -video none -sound none -nothrottle -seconds_to_run {sec} -skip_gameinfo -autoboot_script /tmp/et.lua -autoboot_delay 0".split(),env=dict(os.environ,SDL_VIDEODRIVER='dummy'),capture_output=True,text=True).stdout
    return n,[l.split()[1:] for l in r.split('\n') if l.startswith('VT')]
a=[int(x) for x in sys.argv[1].split(',')]; b=[int(x) for x in sys.argv[2].split(',')]
n,q=run(a,b,int(sys.argv[3])); print("should be %08X is"%n,q[-1],len(q),"changes"); p=1
for k in range(4):
    f=[int(x[0]) for x in q[p:p+a[k]]]; p+=a[k]
    if len(f)>1: g=sorted(y-x for x,y in zip(f,f[1:])); print(k,f[0],f[-1],"fiftieths a step: mean",round(sum(g)/len(g),2),"worst",g[-3:])
