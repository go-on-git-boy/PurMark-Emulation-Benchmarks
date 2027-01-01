"""film_hs.py SCENE K BYTES OUT MOST LAMBDA PASSES INSTRUCTIONS [PICTURES] : runs the packer for a scene"""
import sys,subprocess,numpy as np
a=sys.argv; k,n=int(a[1]),int(a[9]) if len(a)>9 else None; i=np.load(f'idx{k}.npy'); i=i[:n] if n else i; p=np.load(f'pal{k}.npz')
subprocess.run(['./pack',str(len(i)),a[2],a[3],a[4],a[5],a[6],a[7],a[8] if float(a[8]) else '1e30',str(len(p['c']))],input=p['lab'].tobytes()+p['c'].tobytes()+i.tobytes(),check=True)
