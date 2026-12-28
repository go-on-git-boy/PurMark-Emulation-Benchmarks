"""sound.py : the song for a console. chip pcm8, pcm8u: the recording itself, 8 bit. sn76489, ay, gb: as notes (show/notes.npz: three tones, noise and the microphone's voice, 60 times a second, found in the recording).
Note data: for every sixtieth of a second: how many bytes, then bytes for the chip. 255: go on in the next bank. 254: the end"""
import os,wave,subprocess,numpy as np
def make(L,H):
    s=L.get('sound',{}); chip=s.get('chip','none'); G=s.get('gain',[1.]*4); G=G if isinstance(G,list) else [G]*4; part=lambda sec:G[min(3,max(0,int((sec-4)//10.5)))] # gain: one number for each scene, set by tune.py
    if chip.startswith('pcm8'):
        w=os.environ.get('MUSIC') or next((p for p in (H+'/show/out/music.wav',) if os.path.exists(p)),None); assert w,'the recording is missing: show/build.sh puts it at show/out/music.wav'
        r=subprocess.run(['ffmpeg','-v','error','-i',w,'-t','46','-ac','1','-ar',str(s['rate']),'-af','volume='+'+'.join(f"{G[k]}*between(t\\,{a}\\,{b})" for k,(a,b) in enumerate(((0,14.5),(14.5001,25),(25.0001,35.5),(35.5001,60))))+f":eval=frame,alimiter=limit={s.get('limit',0.6)}:level=false",'-f','s16le','-'],capture_output=True,check=True).stdout; x=np.frombuffer(r,'<i2').astype(int); x=np.clip(np.round(x/256),-128,127); return (x+(128 if chip=='pcm8u' else 0)).astype(np.uint8 if chip=='pcm8u' else np.int8).tobytes()
    if chip=='none': return b''
    z=np.load(H+'/show/notes.npz'); N=2760; f=z['f']; a=z['a'].copy(); no=z['noise']; vf,va=z['vf'],z['va']; out=[]; last={}
    def tone(k,t):
        if k==2 and va[t]>0: return max(vf[t],60),va[t]*.12
        return f[k,t//5],a[k,t]
    db=lambda v,ref:-20*np.log10(max(v,1e-5)/ref)
    for t in range(N):
        b=[]; gain=part(t/60)
        def put(key,v,*by):
            if last.get(key)!=v: last[key]=v; b.extend(by)
        if chip in('sn76489','ay'):
            clk=s['clock']/(32 if chip=='sn76489' else 16); top=1023 if chip=='sn76489' else 4095
            for k in range(3):
                q,v=tone(k,t); n=clk/q
                while n>top: n/=2
                n=int(round(n)); d=db(v*gain,.06); 
                if chip=='sn76489': put(('f',k),n,0x80|k<<5|n&15,n>>4); u=int(np.clip(round(d/2),0,15)) if d<26 else 15; put(('v',k),u,0x90|k<<5|u)
                else: put(('f',k),n&255,k*2,n&255); put(('F',k),n>>8,k*2+1,n>>8); u=int(np.clip(15-round(d/3),0,15)) if d<30 else 0; put(('v',k),u,8+k,u)
            d=db(no[t]*gain,.03)
            if chip=='sn76489': put('n',0,0xE4); u=int(np.clip(round(d/2),0,15)) if d<20 else 15; put('nv',u,0xF0|u)
        elif chip=='gb': # pairs: register, value
            for k in range(2):
                q,v=tone(k,t); n=2048-131072/max(q,65); n=int(np.clip(round(n),0,2047)); u=int(np.clip(round(15*v*gain/.06),0,15)); g=0x10 if k==0 else 0x15
                if last.get(k)!=(n,u): last[k]=(n,u); b+=[g+1,0x80,g+2,u<<4|(0 if u else 8),g+3,n&255,g+4,0x80|n>>8]
            q,v=tone(2,t); n=int(np.clip(round(2048-65536/max(q,33)),0,2047)); u=[0,3,2,1][int(np.clip(round(3*v*gain/.05),0,3))]; put('wv',u,0x1C,u<<5); put('wf',n,0x1D,n&255,0x1E,n>>8)
            u=int(np.clip(round(15*no[t]*gain/.03),0,15)); put('nv',u,0x21,u<<4|(0 if u else 8),0x22,0x14,0x23,0x80)
        out.append(bytes([len(b)])+bytes(b))
    d=bytearray(); bank=L['rom']['bank']
    for p in out+[b'\xfe']:
        if bank and len(d)%bank+len(p)+1>bank: d+=b'\xff'; d+=bytes(-len(d)%bank)
        d+=p
    return bytes(d)
