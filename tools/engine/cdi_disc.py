# cdi_disc.py ROM disc.pkl OUT NAME : cdimono1.zip with our start program, and a CHD disc (mode 2): from sector 16 on, data sectors and sound sectors (XA ADPCM, 18.9 kHz)
import sys,struct,hashlib,zipfile,pickle,wave
def sound(path,secs):
    """the recording as XA sectors: 4 bits a step"""
    import numpy as np
    rate=18900; f=wave.open(path); R=f.getframerate(); x=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,f.getnchannels()).mean(1)
    k=rate/R*.92; h=np.arange(-160,161); h=np.sinc(h*k)*k*np.kaiser(321,7); x=np.convolve(x,h,'same'); n=int(secs*rate)//4032*4032+4032
    w=np.interp(np.arange(n)*R/rate,np.arange(len(x)),x,right=0); s=np.clip(w,-32000,32000).astype(int).tolist()
    F=((0,0),(60,0),(115,-52),(98,-55)); a=b=0; out=bytearray(); k=0
    for g in range(n//224):
        heads=[]; vals=[]
        for u in range(8):
            S=s[k:k+28]; k+=28; best=None
            for fi,(f0,f1) in enumerate(F):
                p,q=a,b; mx=0
                for v in S: mx=max(mx,abs(v-((p*f0+q*f1+32)>>6))); p,q=v,p
                sh=12
                while sh>0 and (7<<12>>sh)<mx: sh-=1
                p,q=a,b; e=0; o=[]
                for v in S:
                    pr=(p*f0+q*f1+32)>>6; m=((v-pr)*(1<<sh)+2048)>>12; m=7 if m>7 else -8 if m<-8 else m; r=((m<<12)>>sh)+pr; r=32767 if r>32767 else -32768 if r<-32768 else r; e+=(v-r)*(v-r); o.append(m&15); q=p; p=r
                if best is None or e<best[0]: best=(e,fi<<4|sh,o,p,q)
            heads.append(best[1]); vals.append(best[2]); a,b=best[3],best[4]
        h=heads; out+=bytes(h[:4]+h[:4]+h[4:]+h[4:])
        for i in range(28): out+=bytes(vals[2*j][i]|vals[2*j+1][i]<<4 for j in range(4))
    return bytes(out)
def build(rom,sectors,out,name):
    assert len(rom)<=0x80000,('start program too big',len(rom)); rom=rom.ljust(0x80000,b'\xff'); none=b'An empty file that only holds the place of a part the emulator does not run.\n'
    z=zipfile.ZipFile(out+'/cdimono1.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9)
    def add(n,d): i=zipfile.ZipInfo(n,(2026,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,d)
    add('cdi200.rom',rom)
    for n in('zx405037p__cdi_servo_2.1__b43t__llek9215.mc68hc705c8a_withtestrom.7201','zx405042p__cdi_slave_2.0__b43t__zzmk9213.mc68hc705c8a_withtestrom.7206'): add(n,none.ljust(0x2000,b'\0'))
    z.close()
    bcd=lambda v:(v//10)<<4|v%10
    def sector(i,kind,body):
        m=i+150; head=b'\0'+b'\xff'*10+b'\0'+bytes((bcd(m//4500),bcd(m//75%60),bcd(m%75),2))
        sub,size={'d':(bytes((1,0,0x08,0)),2048),'a':(bytes((1,1,0x64,0x04)),2324),'n':(bytes((1,0,0x08,0)),2048)}[kind]
        assert len(body)<=size,(len(body),size)
        return (head+sub*2+body.ljust(size,b'\0')).ljust(2352,b'\0')+b'\0'*96
    all_=list(sectors); N=(len(all_)+150+7)//8*8; all_+=[('n',b'')]*(N-len(all_))
    UNIT=2448; HB=UNIT*8; raw=b''.join(sector(i,*s) for i,s in enumerate(all_)); hunks=len(raw)//HB
    meta=b'TRACK:1 TYPE:MODE2_RAW SUBTYPE:NONE FRAMES:%d PREGAP:0 PGTYPE:MODE1 PGSUB:RW POSTGAP:0\0'%N
    mapo=124; metao=mapo+hunks*4; first=(metao+16+len(meta)+HB-1)//HB
    sha=hashlib.sha1(raw).digest(); whole=hashlib.sha1(sha+b'CHT2'+hashlib.sha1(meta).digest()).digest()
    hd=b'MComprHD'+struct.pack('>II',124,5)+b'\0'*16+struct.pack('>QQQII',len(raw),mapo,metao,HB,UNIT)+sha+whole+b'\0'*20
    mp=b''.join(struct.pack('>I',first+i) for i in range(hunks))
    d=hd+mp+struct.pack('>4sIQ',b'CHT2',1<<24|len(meta),0)+meta; open(out+'/'+name+'.chd','wb').write(d.ljust(first*HB,b'\0')+raw)
if __name__=='__main__': build(open(sys.argv[1],'rb').read(),pickle.load(open(sys.argv[2],'rb')),sys.argv[3],sys.argv[4])
