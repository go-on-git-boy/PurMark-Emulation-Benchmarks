"""describe.py DREAMCAST_SOURCE : writes show.json (the show in words and numbers) and show.npz (for each of the 4 x 600 steps: camera, and where every figure stands and how big it is).
Everything is read or calculated from the Dreamcast game's own source. It stops if the calculated check number isn't the Dreamcast's own"""
import sys,re,json,subprocess,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); D=sys.argv[1]; r=lambda n:open(os.path.join(D,n)).read()
B,S,A,L,J,P=(r(n) for n in ('benchmark.c','shapes.h','art.h','load.h','jokes.h','scenes.h'))
def one(pat,t,f=int): m=re.search(pat,t); assert m,pat; return f(m.group(1))
def arr(name,t): t=t[t.index(name):]; t=t[t.index('=')+1:t.index(';')]; return json.loads(re.sub(r'(-?\d*\.\d+)f?',lambda m:str(float(m.group(1))),t).replace('{','[').replace('}',']'))
p=subprocess.run([H+'/out/describe'],capture_output=True,text=True); check=p.stdout.strip(); assert check=='D4CAB48B',f'check number {check}, should be D4CAB48B: the Dreamcast source has changed or this computer calculates differently'
NAMES=['FLIGHT','RACE','CROWD','BATTLE']; STEPS=one(r'#define STEPS (\d+)',B); SLOT=one(r'#define SLOT (\d+)',B); INTRO=one(r'#define INTRO (\d+)',B)
# marks: c chain of cats (number, -, which cat), e eye, k car (tower, how high), g finish line, m comedian 0 and microphone 1, l laughter, a audience, s strings (kitten, 0 guitar 1 bend 2 paw), t kitten, p player
KIND=dict(c='cat',e='eye',k='car',g='finish',m='comedian',l='laughter',a='audience',s='string',t='kitten',p='player'); tab={}; cam=np.zeros((4,STEPS,14),np.float32); light={}; sc=0; step=-1; buf=[]
def flush(sc,step):
    for c,i,k,id_,x,y,s in buf:
        n=f"{sc}/{KIND[c]}{i}"+(f".{k}" if c in 'ksm' else ''); t=tab.setdefault(n,np.full((STEPS,4),np.nan,np.float32)); t[step]=(x,y,s,id_)
    buf.clear()
for l in p.stderr.splitlines():
    q=l.split()
    if q[0]=='C': sc,step=int(q[1]),int(q[2]); cam[sc,step]=[float(v) for v in q[3:]]; flush(sc,step)
    elif q[0]=='L': light[int(q[1])]=dict(light=q[2:6],haze=dict(color=q[6],start=float(q[7]),full=float(q[8])) if q[9]=='1' else None)
    elif q[0]=='scene': pass
    else: buf.append((q[0],int(q[2]),int(q[3]),int(q[4]),*map(float,q[5:8])))
tab={k:(v[:1] if 'audience' in k else v) for k,v in tab.items()}
np.savez_compressed(H+'/show.npz',camera=cam,**tab)
hx=lambda c:'%02x%02x%02x'%tuple(int(v) for v in c); unit=lambda c:hx([round(v*255) for v in c]); clay=re.search(r'enum \{ (EYE[^}]*)COLORS',S).group(1).strip(',').split(',')
WHAT=["a chain of cats, each falling upward out of the mouth of the one below, over a land of breathing loudspeakers","cars driven by smaller cars, on a tongue between teeth; the finish line walks backwards","a microphone tells the jokes, the comedian is its stand; the laughter walks in; the audience laughs, then all look at you","a band plays its own funeral; seven kittens hang on the strings of a giant guitar"]
# how the renderer draws one thing alone: LAYERS bits and settings, see render/patch.py
DRAW=[dict(land_and_sky=dict(LAYERS=1<<1),loudspeakers=dict(LAYERS=1<<2),people=dict(LAYERS=1<<3),strings_and_eye=dict(LAYERS=1<<4),chain=dict(LAYERS=1<<5),one_cat='HEAD=n NECKP=n',see_through=dict(LAYERS=1<<16)),
 dict(road_and_sky=dict(LAYERS=1<<1),teeth=dict(LAYERS=1<<2),cars=dict(LAYERS=1<<3),finish_and_eye=dict(LAYERS=1<<4),one_car='CAR=n LEVEL=n'),
 dict(room=dict(LAYERS=1<<1),comedian=dict(LAYERS=1<<2),laughter=dict(LAYERS=1<<3),audience=dict(LAYERS=1<<4),microphone='MICONLY=1'),
 dict(stage=dict(LAYERS=1<<1),loudspeakers_and_eyes=dict(LAYERS=1<<2),guitar=dict(LAYERS=1<<3),strings=dict(LAYERS=1<<4),kittens=dict(LAYERS=1<<5),band=dict(LAYERS=1<<6),audience=dict(LAYERS=1<<7),one_kitten='KIT=n')]
sky=arr('sky[4][3][3]',A); fig=lambda k:{n.split('/')[1]:dict(zip(('first','last'),(int(np.where(~np.isnan(v[:,0]))[0][0]),int(np.where(~np.isnan(v[:,0]))[0][-1])))) for n,v in tab.items() if n.startswith(f'{k}/') and 'audience' not in n}
out=dict(about="The Dreamcast show of PurMark. Made by describe.py from the Dreamcast source, don't edit. Places are points of a 640x480 screen; size is how many points one unit of the scene takes there. Every step of all figures: show.npz",
 version=one(r'#define VERSION (\d+)',L),check=check,pictures_a_second=60,title_pictures=INTRO,scene_steps=STEPS,scene_slot_pictures=SLOT,result_page_at_second=(INTRO+4*SLOT)/60,
 words=dict(title=[m for m in re.findall(r'middle\([^;]*?"([^"]+)"\)',B[B.index('APART void intro'):B.index('static void tenth')])]+['VERSION n'],results=['YOU HAVE BEEN MEASURED','SCENE','GAME FPS','LOWEST','SAME RUN CHECK','THAT IS ALL OF YOU.']),
 word_colors={k:v for k,v in re.findall(r'#define (GREY|BONE_|GOLD_|ROSE) 0xff([0-9a-f]{6})',B)},
 bar=dict(zip(('x','y','w','h'),map(int,re.search(r'quad\((\d+),(\d+),(\d+),(\d+),80',B).groups()))),
 materials=dict(zip(clay,map(hx,arr('clay[COLORS][3]',S)))),furs=[[hx(c) for c in f] for f in arr('furs[8][3][3]',S)],
 scenes=[dict(name=n,start_second=(INTRO+k*SLOT)/60,what=WHAT[k],sky_top_middle_bottom=[unit(c) for c in sky[k]],**light[k],zoom=float(cam[k,0,12]),draw=DRAW[k],figures=fig(k)) for k,n in enumerate(NAMES)],
 jokes=dict(note='CROWD: at 30 steps a second: step, which sound, speed (4096 is 1), loudness (128 is 1)',list=arr('JOKE[][4]',J),mouth_open_0_to_255=arr('WIDE_OPEN[300]',J)),
 sound=dict(loudness_lufs=-20,tolerance=1.5,highest_peak_dbfs=-4,note='every scene fades in and out and has its own riff'))
json.dump(out,open(H+'/show.json','w'),indent=1); print('show.json: check number',check,'as on the Dreamcast;',len(tab),'figures')
