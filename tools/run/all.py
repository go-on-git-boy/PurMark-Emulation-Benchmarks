"""all.py REPOSITORY [WORD ...] : runs every published benchmark for which this computer has a core and compares the check number with its README. Prints only what isn't right, and a sum. WORD: only folders with this word"""
import sys,os,re,glob,subprocess,json,tempfile
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import check as C
CORE={**dict.fromkeys(['sms','gg','sg1000','genesis','sega-cd','sega-pico'],'genesis_plus_gx'),'32x':'picodrive','gb':'gambatte','gbc':'gambatte','gba':'mgba','nes':'nestopia','snes':'snes9x','turbografx-16':'mednafen_pce_fast','supergrafx':'mednafen_supergrafx','wonderswan':'mednafen_wswan','wonderswan-color':'mednafen_wswan','virtual-boy':'mednafen_vb','atari2600':'stella','atari5200':'a5200','atari7800':'prosystem','colecovision':'gearcoleco','vectrex':'vecx','odyssey2':'o2em','atari-lynx':'handy','neo-geo-pocket':'mednafen_ngp','neo-geo-pocket-color':'mednafen_ngp','jaguar':'virtualjaguar','ps1':'pcsx_rearmed','n64':'mupen64plus_next','nds':'desmume','supervision':'potator','uzebox':'uzem','pokemon-mini':'pokemini','channelf':'freechaf','arduboy':'arduous','pcfx':'mednafen_pcfx'}
def one(d):
    s=os.path.basename(d); c=C.core(CORE.get(s,'-')); t=open(d+'/README.md').read(); m=re.search(r'has to (?:show|be) [*`]*([0-9A-F]{8})',t); g=[f for f in glob.glob(d+'/*') if os.path.isfile(f) and f.rsplit('.',1)[-1].lower() not in('md','png','zip','txt','patch')]
    g=[f for f in g if f.endswith('.cue')] or g
    if not c or not g or not m: return None
    n=re.search(r'version (\d+)',t.split('\n')[0]); old='PurMark look' if re.search(r'same show as|new look of PurMark',t) else 'old look'
    with tempfile.TemporaryDirectory() as T: r=subprocess.run([sys.executable,H+'/check.py',c,g[0],'--expect',m[1],'--quick','--title',s],capture_output=True,text=True,cwd=T)
    return s,old,(r.stdout or r.stderr[-300:]).strip()
def main():
    R=sys.argv[1]; D=sorted(d for d in glob.glob(R+'/*/*') if os.path.exists(d+'/README.md') and (len(sys.argv)<3 or any(w in d for w in sys.argv[2:])))
    with ThreadPoolExecutor(max(1,os.cpu_count()//2)) as X: O=[o for o in X.map(one,D) if o]
    bad=[]
    for s,l,t in O:
        num=re.search(r'check (\S+) ',t); f=[x for x in t.split('\n')[1:] if 'check number' in x or 'did not run' in x or 'not found' in x or 'silent' in x or ('scenes take' in x and abs(float(re.search(r'take ([\d.]+)',x)[1])-42)>1.5)] or ([] if 'FAULT' not in t.split('\n')[0] or len(t.split('\n'))>1 else [t])
        if f: bad.append(s); print(f'{s} ({l}):'); [print('  ',x.strip()) for x in f]
    print(f'{len(O)} benchmarks ran, {len(O)-len(bad)} are right'+(f', look at: {", ".join(bad)}' if bad else ''))
main()
