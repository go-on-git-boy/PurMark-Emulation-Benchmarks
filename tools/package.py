"""package.py MADE_FOLDER CHECK_FOLDER [OUT] : makes the folder for the public repository from a checked game: game file, pictures.png, preview.png, README.md, source/, licenses and credits. Refuses if check.py found a fault.
Pictures are the console's own, from check.py's run. More lines for the README: [readme] in the limits file, differs = ["..."], notes = ["..."]"""
import sys,os,re,json,shutil,hashlib,tomllib
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); M,K=(os.path.abspath(a) for a in sys.argv[1:3]); J=json.load(open(M+'/made.json')); R=json.load(open(K+'/result.json')); L=tomllib.load(open(M+'/limits.toml','rb')); rm=L.get('readme',{}); O=os.path.abspath(sys.argv[3] if len(sys.argv)>3 else 'package'); D=f"{O}/{J['group']}"; g=M+'/'+J['file']
if R['faults']: sys.exit('not packed, first repair: '+'; '.join(R['faults']))
if R['check']!=J['check']: sys.exit(f"not packed: check number {R['check']}, should be {J['check']}")
if R['md5']!=hashlib.md5(open(g,'rb').read()).hexdigest(): sys.exit('not packed: the game was built again after it was checked, run check.py once more')
shutil.rmtree(D,ignore_errors=True); os.makedirs(D); shutil.copy(g,D); T=[M+'/'+n for n in re.findall(r'FILE "([^"]+)"',open(g).read())] if g.endswith('.cue') else []; [shutil.copy(f,D) for f in T+[M+'/'+n for n in ('pcfx.rom','aes.zip') if os.path.exists(M+'/'+n)]]; kb=sum(os.path.getsize(f) for f in [g]+T)//1024; url='https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/'+J['group']+'/'+J['file'].replace(' ','%20')
S=[Image.open(f'{K}/still-{i}.png') for i in range(5)]+[Image.open(K+'/result.png')]; w,h=S[0].size; z=max(1,round(640/w)); W,Hh=640,480; im=Image.new('RGB',(3*W+24,2*Hh+16),(255,255,255))
fit=lambda p:p.resize((w*z,h*z),Image.NEAREST).resize((W,round(W*h*z/(w*z)) if L['screen'].get('fit')=='crop' or J['group'].startswith('handhelds') else Hh),Image.LANCZOS)
for i,p in enumerate(S): q=fit(p); im.paste(q,(6+i%3*(W+6),5+i//3*(Hh+6)+(Hh-q.height)//2))
im.save(D+'/pictures.png',optimize=True); fit(S[4]).resize((320,240 if fit(S[4]).height==Hh else round(320*h/w)),Image.LANCZOS).save(D+'/preview.png',optimize=True)
os.makedirs(D+'/source'); shutil.copytree(M+'/src',D+'/source',dirs_exist_ok=True); shutil.copy(M+'/limits.toml',D+'/source/'); [os.remove(D+'/source/'+n) for n in ('show.err','where.h') if os.path.exists(D+'/source/'+n)]; music=L.get('sound',{}).get('chip','none'); eng=L.get('engine','')
TOOL={'vb':('gcc','v810-gcc (github.com/jbrandwood/v810-gcc, commit 7d37f0e), python3','helpers of libgcc, under the GPL with the GCC Runtime Library Exception, which frees programs from it'),'lynx':('llvm-mos','llvm-mos (LLVM_MOS=its folder), cc65, python3',"the file's head and first small loader of the cc65 library, Copyright (C) 2011 Karri Kaksonen (zlib license), and helpers of the llvm-mos compiler (Apache License 2.0 with LLVM Exceptions)"),'ngpc':('sdcc','sdcc, python3',None),'ngp':('sdcc','sdcc, python3',None),'ws':('wcc','Open Watcom 2 (WATCOM=its folder), nasm, python3','parts of the Open Watcom C library (32 bit arithmetic), under the Sybase Open Watcom Public License'),'vsmile':('gcc','gcc, python3 with pycparser',None),'sms':('sdcc','sdcc, python3','helpers of the SDCC library, under the GPL with an exception that frees programs linked with it'),'gb':('sdcc','sdcc, python3','helpers of the SDCC library, under the GPL with an exception that frees programs linked with it'),'neocd':('gcc','gcc-m68k-linux-gnu, sdcc (sdasz80), python3',None),'neogeo':('gcc','gcc-m68k-linux-gnu, sdcc (sdasz80), python3',None),'gba':('gcc','gcc-arm-none-eabi, python3','helpers of libgcc, under the GPL with the GCC Runtime Library Exception, which frees programs from it'),'vircon32':('','the Vircon32 tools of github.com/vircon32/ComputerSoftware (folder DevelopmentTools, built with cmake; VT = that folder of programs, VI = its Data/include), ffmpeg','the headers video.h, audio.h and time.h of the Vircon32 tools, Copyright Javier Carracedo (3-Clause BSD license)'),'pcfx':('gcc','v810-gcc (github.com/jbrandwood/v810-gcc, commit 7d37f0e), python3','helpers of libgcc, under the GPL with the GCC Runtime Library Exception, which frees programs from it. The steps for the disc drive follow liberis by Alex Marshall, MIT license')}.get(eng,('','see build_%s.sh'%eng,None))
open(D+'/source/build.sh','w').write(f'#!/bin/bash\n# build.sh OUT : makes the game from the files here. Needs {TOOL[1]}\nset -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; bash build_{eng}.sh "$O"\n')
notes=music not in('none','pcm8','pcm8u','adpcm'); used=[("**Music:** \"RIFFAGE\" by go-on-git-boy (guitar recorded, drums programmed), under the same license."+(" Played as notes by the console's sound chip." if notes else '')),("**Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0)."+(' Only their pitch and loudness.' if notes else '')),"**Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0)."]
if music=='none': used=used[2:]
open(D+'/source/SOURCES.md','w').write('# What this benchmark is made of\nProgram, scenes, cat, band, pictures and letters: our own, from the Dreamcast version. License: PolyForm Noncommercial 1.0.0, may be bundled with consoles and games, never sold.\n\n'+'\n'.join('- '+u for u in used)+('\n- **Linked in:** '+TOOL[2]+'.' if TOOL[2] else '')+'\n')
if music!='none': open(D+'/source/MUSIC-LICENSE.txt','w').write('RIFFAGE. Music by go-on-git-boy (guitar recorded, drums programmed).\nLicense: PolyForm Noncommercial 1.0.0, the same as the benchmarks: free to share, change and reuse, never for money.\nThe voice of the microphone in CROWD: "Gastric Distress" by LFA, https://opengameart.org/content/gastric-distress, CC0 1.0 (public domain).\n')
pps=[60/e for e in J['every']]; rate=', '.join(f'{p:g}' for p in pps); game=R.get('game_fps',[60]*4); up='../'; still=['The camera stands still, ground and road run as loops.'] if J['camera']=='still' else []; steps=[f'A new picture comes {rate} times a second in the four scenes; the game itself runs at 60 steps a second.'] if min(pps)<60 else []
dif=still+steps+["Fewer colors: every color is the console's nearest one, in flat areas."]+(['Mist, smoke and light rays are left out or simpler.'])+(["The music is the same song played as notes, not the recording."] if notes else [])+rm.get('differs',[])
PICTURES="| PICTURES, LOWEST | New pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. 30 is full speed. |"
GAME_ROW=f"""| GAME FPS, LOWEST | Steps of the game a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be {'60 in every scene' if min(game)>=59.4 else ', '.join('%g'%x for x in game)}. |"""
T=f"""# {J['name']} Benchmark, version {J['version']}

[All games of this group]({up}README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download {J['file']}]({url})** ({kb} KB, for the {J['name']})

It plays by itself, needs no button and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes {rm.get('seconds',41.9)} seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | **Speed in per cent = {rm.get('speed',4193)} / your measured seconds.** |
{PICTURES if L.get('page',{}).get('note') else GAME_ROW}
| SAME RUN CHECK | **Version {J['version']} has to show `{J['check']}`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- A full run on a computer gave the right number in {R['core']}. No other emulator was tried.
- **It has not been run on a handheld yet**, nor on a real console.
{chr(10).join('- '+n for n in rm.get('notes',[]))}
<details>
<summary><b>Build</b></summary>

`bash source/build.sh "{J['file']}"` on Ubuntu 24.04 with {TOOL[1]}.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by the console's maker.

{chr(10).join('- '+u for u in used)}
{('One part by others is linked into it: '+TOOL[2]+'.') if TOOL[2] else 'No library is linked in.'}
"""
open(D+'/README.md','w').write(T); import userpage; userpage.clean(D+'/README.md'); print(f"packed: {D} ({J['file']}, {kb} KB, md5 {R['md5'][:8]}, check {J['check']})")
