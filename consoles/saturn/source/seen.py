# seen.py RAM who.json game.elf OLD > seen.json : the run is the same every time, so faces that are never seen in it can be left out. A build with -DSEEN notes every face it draws at 0x060C0000; RAM is the main memory after the whole run.
# After a change of the scenes: remove seen.json, build with -DSEEN, run it to the result page, use this, build again
import sys,json,subprocess
r=open(sys.argv[1],'rb').read(); who=json.load(open(sys.argv[2])); at={l.split()[2]:int(l.split()[0],16) for l in subprocess.run(['sh-elf-nm',sys.argv[3]],capture_output=True,text=True).stdout.split('\n') if len(l.split())==3}
swap=lambda n:b''.join(r[i:i+n][::-1] for i in range(0,len(r),n)); v=next(v for v in [q[k:] for q in (r,swap(2),swap(4)) for k in (0,1<<20)] if v[0xBFFF0:0xBFFF4]==b'SEEN'); o={}; a=b=0
for n,l in who.items():
    t=n[:n.rindex('_f')]; s=o.setdefault(t,[]); s+=[k for i,k in enumerate(l) if v[0xC0000+(at['_'+n]-0x06000000>>4)+i]]; a+=len(l)
b=sum(map(len,o.values())); print(b,'of',a,'faces are seen; never seen at all:',[t for t in o if not o[t]],file=sys.stderr); json.dump({t:s or who[t+'_f0'][:1] for t,s in o.items()},sys.stdout)
