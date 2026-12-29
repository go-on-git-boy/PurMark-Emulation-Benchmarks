# tables.py : part of pack.py: the music for the three tone voices and the noise of the SN76489, as numbers
A=np.load(HERE+'/../intv/arr2.npz'); f=A['f']; a=A['a']; no=A['noise']; vf=A['vf']; va=A['va']
sc_=np.array([4]*240+sum([[i]*630 for i in range(4)],[])+[3]*3000)[:3000]
g=np.array([float(x) for x in os.environ.get('GAIN','7.0 6.8 4.6 7.0 3.4').split()])[sc_]
LOUD=float(os.environ.get('LOUD','.50')); NOISE=float(os.environ.get('NOISE','.28')); FART=float(os.environ.get('FART','1.5'))
def att(x): return np.where(x<.004,15,(-10*np.log10(np.maximum(x,1e-6))).round().clip(0,15)).astype(int)   # steps of 2 dB
def period(hz): # the chip reaches down to 110 Hz: notes below come an octave higher
    hz=np.maximum(hz,0).astype(float); hz=np.where((hz>0),np.where(hz<110,hz*2,hz),0); hz=np.where((hz>0)&(hz<110),hz*2,hz)
    return np.where(hz>0,(3579545/32/np.maximum(hz,1)).round().clip(1,1023),0).astype(int)
V=att(a/a.max()*g*LOUD); nz=att(no/no.max()*g*NOISE)
V[2,1500:2130]=15   # in CROWD the third voice belongs to the fart alone
MW=(V[0]<<12|V[1]<<8|V[2]<<4|nz)[:3000:2]
NW=period(f).T.reshape(-1)
vm=np.arange(1500,2130); fa=np.where(va>.004*va.max(),att((va/va.max())**.4*.5*10**(-FART/20)),15)[vm]
FW=fa<<12|np.where(fa<15,period(np.maximum(vf[vm],50)),0)
if os.environ.get("MUTE"): FW=FW|0xF000
def arr(n,v): return 'static const u16 %s[%d]={'%(n,len(v))+','.join(str(int(x)) for x in v)+'};\n'
TABLES=arr('MW',MW)+arr('NW',NW)+arr('FW',FW)
sys.path.insert(0,HERE+'/..')
from common import font8
ABC='0123456789ABCDEF. NSIOTHULGKMPRVWY'; F8=font8(1)
TABLES+='static const u8 FNT[%d][8]={'%len(ABC)+','.join('{'+','.join(map(str,F8[(ord(c)-32)*8:(ord(c)-32)*8+8]))+'}' for c in ABC)+'};\n'
for n,t in (('YES','AS IT SHOULD BE'),('NO','NOT AS IT SHOULD BE'),('H1','THIS GAME NEEDS A SETTING'),('H2','IN PICODRIVE SET THE MASTER'),('H3','SYSTEM ROM MAPPING TO SEGA'),('H4','THEN START THE GAME AGAIN')): TABLES+='static const u8 %s[%d]={'%(n,len(t))+','.join(str(ABC.index(c)) for c in t)+'};\n'
