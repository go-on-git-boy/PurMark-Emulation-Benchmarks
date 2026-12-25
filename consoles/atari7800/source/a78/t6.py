from build78 import *; from figs78 import *; import strings78
from scenes78 import plan
import time
def bg(P):
    jobs=[]
    for s,Z in enumerate(P):
        for i,z in enumerate(Z): jobs.append((z[0],CHS[s],3 if i==0 or s==3 and i in (8,9,10,11) else 4,None))
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(fitz,jobs))
    return [R[s*14:s*14+14] for s in range(4)]
if __name__=='__main__':
    t=time.time(); P=plan(); R=bg(P); pickle.dump((R,[[[z[1](q) for q in range(600)] for z in Z] for Z in P]),open('/tmp/bg.pkl','wb')); print(round(time.time()-t))
    ex=ProcessPoolExecutor(4); F=[f.result() for f in [ex.submit(g) for g in (flight,race,crowd,battle)]]; pickle.dump(F,open('/tmp/figs.pkl','wb')); print(round(time.time()-t))
