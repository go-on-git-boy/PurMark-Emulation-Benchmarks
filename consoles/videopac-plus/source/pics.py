"""pics.py : the Dreamcast's pictures at 320 x 250 -> picN.npy (0 to 3 the scenes, 4 title, 5 result)"""
import sys,os,numpy as np; T=os.environ.get('TOOLS') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tools'); sys.path.insert(0,T); import make as M
from concurrent.futures import ProcessPoolExecutor
EVERY=5 # sixtieths a picture: 12 pictures a second
L=dict(name='VIDEOPAC+',version=2,screen=dict(size=[320,250]),show=dict(every=[5,5,5,5],camera='still',sparks=0),color=dict(space='rgb555'),page=dict(width=36,height=28,indent=2,title_rows=[24.3,25.6,27]))
def one(k):
    steps=[i*EVERY for i in range(120)] if k<4 else [120] if k==4 else [190]; a=M.render(L,k,steps)
    if os.environ.get('PAGES'): M.pages(L,k,a)
    np.save(f'pic{k}.npy',a.astype(np.uint8)); return k,a.shape
if __name__=='__main__':
    with ProcessPoolExecutor(3) as X:
        for r in X.map(one,range(6)): print(r)
