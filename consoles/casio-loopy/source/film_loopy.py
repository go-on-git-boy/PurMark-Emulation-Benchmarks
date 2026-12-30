"""film_loopy.py SCENE K BYTES OUT .. : runs the packer for a scene"""
import sys,subprocess,numpy as np,os; sys.path.insert(0,os.environ.get('TOOLS') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tools')); import film as F
def run(k,K,by,out,most=90000,lam=40,passes=5,n=None,budget=1e30):
    i=np.load(f'idx{k}.npy'); i=i[:n] if n else i; p=np.load(f'pal{k}.npy'); l=F.lab(p*255./31).astype(np.float32); l[0]=1e4
    subprocess.run(['./pack',str(len(i)),str(K),str(by),out,str(most),str(lam),str(passes),str(budget)],input=l.tobytes()+i.tobytes(),check=True)
if __name__=='__main__': a=sys.argv; run(int(a[1]),int(a[2]),float(a[3]),a[4],*[f(x) for f,x in zip((int,float,int,lambda v:int(v) or None,float),a[5:])])
