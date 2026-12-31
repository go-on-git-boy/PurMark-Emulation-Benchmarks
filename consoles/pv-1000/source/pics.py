"""pics.py : the Dreamcast's title and result pictures without words, 224 x 230 -> pic4.npy, pic5.npy"""
import sys,os,numpy as np; T=os.environ.get('TOOLS') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tools'); sys.path.insert(0,T); import make as M
lay=lambda SZ:dict(name='PV-1000',version=2,screen=dict(size=[SZ,SZ*230//224]),show=dict(every=[5,5,5,5],camera='still',sparks=0),color=dict(space='rgb555'),page=dict(width=36,height=28,indent=2,title_rows=[24.3,25.6,27]))
for k in (4,5): np.save(f'pic{k}.npy',M.render(lay(192 if k==4 else 224),k,[120] if k==4 else [190]).astype(np.uint8))
