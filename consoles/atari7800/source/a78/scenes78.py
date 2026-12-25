"""scenes78.py : the moving pictures behind everything, for all four scenes: for every strip of 16 lines its pictures and which one stands at every step"""
import sys,os; os.environ['PLAIN']='1'; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np; from master import shot
W,H=160,224; G=1<<16; B=lambda *a:sum(1<<i for i in a)
def zones(a): return a[...,:3].reshape(len(a),14,16,W,3).transpose(1,0,2,3,4)
def shot2(*a,**k):
    return shot(*a,**k)
def plan():
    out=[]
    # FLIGHT: the land moves 12 units in 180 steps, the sky stands, the eye looks around
    k=dict(LOOPK=2,CT=1,ST=120,NOBITS=1,SHAKE=.3)
    land=zones(shot(0,0,W,H,B(1,2,3,4)|G,last=178,every=2,GT=2,**k)); eyes=zones(np.stack([shot(0,0,W,H,B(1,2,3,4)|G,GT=t,ET=t,**k) for t in (2,4.4,6.8,8.2)]+[shot(0,0,W,H,B(1,2,3,4)|G,GT=2,ET=2,LID=b,**k) for b in (.5,1)]))
    look=lambda s: 5 if s in range(150,156) or s in range(420,426) else 4 if s in range(146,160) or s in range(416,430) else [0,1,2,3,3,2,1,0][s//75]
    z=[]; D={10:9*0+10,11:10,12:6,13:6}
    for i in range(14):
        if i<5: z.append((land[i][:1],lambda s:0))
        elif i<9: z.append((eyes[i],look))
        elif i==9: z.append((land[i][::6],lambda s:s%180//12))
        else: z.append((land[i][::D[i]//2],lambda s,i=i:s%180//D[i]))
    out.append(z)
    k=dict(LOOPK=3,CT=1,ST=120,NOBITS=1,SHAKE=.3,CAR=99)
    road=zones(shot(1,0,W,H,B(1,2,3)|G,last=20,every=1,GT=2,GATE=0,**k)); eyes=zones(np.stack([shot(1,0,W,H,B(1,2,3,4)|G,GT=t,ET=t,GATE=0,**k) for t in (2,4.4,6.8,8.2)]+[shot(1,0,W,H,B(1,2,3,4)|G,GT=2,ET=2,LID=b,GATE=0,**k) for b in (.5,1)]))
    look2=lambda s: 5 if s in range(560,568) else 4 if s in range(555,573) else [0,1,2,3,3,2,1,0][s//75]
    out.append([(eyes[i],look2) if i<6 else (road[i][::3],lambda s:s%21//3) if i<8 else (road[i],lambda s:s%21) for i in range(14)])
    # CROWD: the cats sit still until they laugh; later all of them look back
    cr=lambda t,**e: shot2(2,t,W,H,B(1,2,4)|G,CT=1,NOBITS=1,MICOFF=1,**e)
    a=zones(np.stack([cr(t) for t in (60,192+3,192+9,192+15,480,540,556,560,565,570)]))
    def f(i):
        def g(s):
            if s<192: return 0
            if s<234: return 1+(s-192)//4%3
            if s<474: return 0
            if s<552: return 4+(s//40)%2
            return 6+(s-552)//4%4
        return g
    out.append([(a[i][:1],lambda s:0) if i<9 else (a[i],f(i)) for i in range(14)])
    a=zones(shot2(3,300,W,H,B(1,2,3,6,7)|G,last=328,every=3,CT=1,NOBITS=1,BAND=2))
    e=zones(shot2(3,300,W,H,B(1,2,3,6,7)|G,last=328,every=3,CT=1,NOBITS=1,BAND=2));
    out.append([(a[i][::3],lambda s:s%30//9%4) if i<3 else (a[i],lambda s:s%30//3) for i in range(14)])
    return out
