# hptune.py STEPS MS SECONDS : how long each step takes in MAME (sixtieths of a second), and the number
import sys,subprocess as sp,os
from tiny import number
H=os.path.expanduser('~')
a=[int(x) for x in sys.argv[1].split(',')]; n,_=number('HP-85',a); d='/tmp/hpt%d'%os.getpid()
os.makedirs(d+'/hp85_rom/hp85bench'); print(sp.run(['python3','tcapri.py',sys.argv[1],sys.argv[2],'%08X'%n,d+'/hp85_rom/hp85bench/hp85bench.bin'],check=True,capture_output=True,text=True).stdout.strip()); sp.run(['python3','hplist.py',d+'/hp85_rom/hp85bench/hp85bench.bin'],check=True)
open(d+'.lua','w').write('''if F then return end local n=0 local s=manager.machine.devices[":cpu"].spaces.program local l=""
F=emu.add_machine_frame_notifier(function() n=n+1 local t="" for i=48,51 do t=t..string.format("%02X",s:read_u8(0x8300+i)) end
if t~=l then l=t local f="" for i=44,47 do f=f..s:read_u8(0x8300+i).."," end print("VT",n,t,f) end if n==100 or n%400==399 then manager.machine.video:snapshot() end end)''')
r=sp.run(f"/tmp/nixmame/bin/mame hp85 -rom1 hp85bench -hashpath {d}/hash -rompath {H}/w/roms;{d} -snapshot_directory {d}/snap -snapview native -cfg_directory /tmp/et -video none -sound none -nothrottle -seconds_to_run {sys.argv[3]} -skip_gameinfo -autoboot_script {d}.lua -autoboot_delay 0".split(' '),env=dict(os.environ,SDL_VIDEODRIVER='dummy'),capture_output=True,text=True).stdout
q=[l.split()[1:] for l in r.split('\n') if l.startswith('VT')]; print("should be %08X is"%n,q[-1],len(q),"changes",d); p=2 if q[0][1]=='00000000' or int(q[1][1],16)==0 else 1
for k in range(4):
    f=[int(x[0]) for x in q[p:p+a[k]]]; p+=a[k]
    if len(f)>1: g=sorted(y-x for x,y in zip(f,f[1:])); print(k,f[0],f[-1],"sixtieths a step: mean",round(sum(g)/len(g),2),"worst",g[-3:])
from tiny import Ref,C
class R2(Ref):
    def prim(s,p):
        r=Ref.prim(s,p)
        if p=='check': s.log.append((''.join('%02X'%x for x in s.M['CK']),s.v['k'],s.v['n']))
        return r
r=R2(C('HP-85',a,0)); r.log=[]; r.run(); m=[x[1] for x in q]
for i,(z,k,s_) in enumerate(r.log):
    if z not in m: print("first difference: scene",k,"step",s_); break
