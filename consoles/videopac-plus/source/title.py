"""title.py : the title and the result page as one drawing each -> t4, t5 (for opt), words.py knows the words"""
import numpy as np,sys,os; from PIL import Image
import post as P; P.BAR=0
def cut():
    a=np.load('pic4.npy')[0]; i=P.one(4,a[None])[0][0]; o=np.zeros((250,320),np.uint8); sky=np.zeros((250,320),bool)
    # everything that is not the cat or the name becomes black: the sky is bands from side to side
    bg=(a==a[:,:1]).all(-1); i[bg]=0; o[10:40]=i[8:38]; o[62:206]=i[76:220]; return o
def cut5():
    a=np.load('pic5.npy')[0]; i=P.one(5,a[None])[0][0]; i[20:240,32:288]=0; return i
if __name__=='__main__':
    for k,o in ((4,cut()),(5,cut5())): o.astype(np.uint8).tofile(f't{k}.bin'); open(f't{k}.txt','w').write(f"{P.A[k]['lum']} 0\n")
