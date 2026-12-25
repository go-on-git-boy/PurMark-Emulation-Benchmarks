# only the backgrounds again
from t6 import *
if __name__=='__main__':
    P=plan(); R=bg(P); pickle.dump((R,[[[z[1](q) for q in range(600)] for z in Z] for Z in P]),open('/tmp/bg.pkl','wb'))
