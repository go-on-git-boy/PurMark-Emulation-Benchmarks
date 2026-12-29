"""relabel.py : the two still pages of the ColecoVision version with this console's name -> pages.npz"""
import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/..')
from common import font8
P=dict(np.load(sys.argv[1])); FONT=np.array(font8(1),np.uint8).reshape(64,8); K,Y2,GY,WH=1,11,14,15
def mid(T,t,y,c,x0,x1):
    T[y:y+8,x0*8:x1*8]=K
    for i,ch in enumerate(t): T[y:y+8,((32-len(t))//2+i)*8:((32-len(t))//2+i+1)*8][np.unpackbits(FONT[ord(ch)-32][:,None],axis=1).astype(bool)]=c
mid(P['title'],'SG-1000',160,WH,10,22); mid(P['res'],'FULL SPEED: 42 SECONDS',97,Y2,4,28); mid(P['res'],'SG-1000, VERSION 3',172,GY,4,28); np.savez_compressed('pages.npz',**P)
