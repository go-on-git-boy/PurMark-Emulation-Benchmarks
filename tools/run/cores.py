"""cores.py OLD_CORE NEW_CORE GAME [GAME ...] : is a faster core still exact? Runs every game in both, compares every picture and all sound, and the processor time. For work on the core pack: OLD is the stock core.
Runs on a PC or on the handheld itself (then it gives the handheld's own speed). Prints one line a game"""
import sys,os,tempfile,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import check as C
a,b=(C.core(x) or sys.exit('no core '+x) for x in sys.argv[1:3]); bad=0
for g in sys.argv[3:]:
    with tempfile.TemporaryDirectory() as T:
        L=[]; us=[]
        for k,c in enumerate((a,b,b,a)): # there and back, so that a computer that warms up is fair to both
            r,e=C.run(c,os.path.abspath(g),f'{T}/{k}',float(os.environ.get('SECS',52)),novideo=True)
            if e: print(f'{os.path.basename(g)}: FAULT {os.path.basename(c)}: {e}'); bad=1; break
            L.append([l.split() for l in open(f'{T}/{k}.log')]); us.append(r['us'])
        if len(us)<4: continue
        n=min(len(L[0]),len(L[1])); p=[i for i in range(n) if L[0][i][1]!=L[1][i][1]]; s=[i for i in range(n) if L[0][i][2]!=L[1][i][2]]; o,w=min(us[0],us[3]),min(us[1],us[2]); worst=lambda l:np.percentile([float(x[3]) for x in l],99)
        bad|=bool(p or s); print(f"{os.path.basename(g)}: "+('same pictures, ' if not p else f'{len(p)} of {n} PICTURES DIFFER, first {p[0]}, ')+('same sound' if not s else f'SOUND DIFFERS from picture {s[0]}')+f' | {o:.0f} -> {w:.0f} us a picture, {(o/w-1)*100:+.0f} % speed | slowest 1 %: {worst(L[0]):.0f} -> {worst(L[1]):.0f} us')
sys.exit(bad)
