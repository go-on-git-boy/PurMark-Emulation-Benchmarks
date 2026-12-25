# viptune.py NAME STEPS.. : how long each scene takes in MAME with TICKS as given; the pictures a second come from the clock of MAME, the number is read from the memory
import sys,subprocess as sp,os,re
from tiny import number
def run(steps,ticks,sec,out='/tmp/vip.bin'):
    n,_=number('VIP',steps); print(sp.run(['python3','t1802.py',','.join(map(str,steps)),','.join(map(str,ticks)),'%08X'%n,out],capture_output=True,text=True).stdout.strip())
    import t1802; at={}; A=t1802.Asm.build
    open('/tmp/vt.lua','w').write('''if F then return end local n=0 local d=manager.machine.devices[":u1"] local s=d.spaces.program local k=-1 local l=""
F=emu.add_machine_frame_notifier(function() n=n+1
if n==60 then local h=io.open("%s","rb"):read("a") for i=1,#h do s:write_u8(i-1,h:byte(i)) end end
if n>90 then local t="" for i=0,3 do t=t..string.format("%%02X",s:read_u8(0xd90+12+32+4+i)) end local x=t.." "..(d.state.R10.value>>8) if t~=l then l=t print("VT",n,x) end end end)'''%out)
    r=sp.run(f"/tmp/nixmame/bin/mame vip -ramsize 4K -rompath {os.path.expanduser('~/w/roms')} -cfg_directory /tmp/vt -video none -sound none -nothrottle -seconds_to_run {sec} -skip_gameinfo -autoboot_script /tmp/vt.lua -autoboot_delay 0".split(),env=dict(os.environ,SDL_VIDEODRIVER='dummy'),capture_output=True,text=True).stdout
    q=[l.split()[1:] for l in r.split('\n') if l.startswith('VT')]; e={}
    for f,c,k in q: e.setdefault(int(k),[]).append(int(f))
    return n,q,e
if __name__=='__main__':
    a=[int(x) for x in sys.argv[1].split(',')]; b=[int(x) for x in sys.argv[2].split(',')]
    n,q,e=run(a,b,int(sys.argv[3])); print("should be %08X is"%n,q[-1][1])
    for k in sorted(e):
        f=e[k]; g=[y-x for x,y in zip(f,f[1:])]; t=sorted(g); print('median top',t[-4:]); print(k,"checks",len(f),"from",f[0],"to",f[-1],"frames a picture, worst",max(g) if g else 0,"mean",round(sum(g)/max(1,len(g)),2))
