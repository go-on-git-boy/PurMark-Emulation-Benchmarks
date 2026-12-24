# colours.py : cm[256], for each pair of the sixteen colours the nearest of the 256 of mode 13 (standard palette)
C=[(0,0,0),(255,255,255),(210,40,40),(250,220,60),(60,90,220),(240,150,40),(20,120,40),(80,190,70),(110,110,120),(180,180,190),(130,80,40),(150,200,250),(100,150,235),(60,90,190),(170,70,190),(60,200,220)]
P=[]
for b in range(256):
    t=b&3; P.append(tuple(17*v for v in ((b>>4&1)*8+(b>>2&1)*4+t,(b>>6&1)*8+(b>>5&1)*4+t,(b>>7&1)*8+(b>>3&1)*4+t)))
o=[]
for i in range(256):
    m=[(p+q)/2 for p,q in zip(C[i>>4],C[i&15])]; o.append(min(range(256),key=lambda k:3*(P[k][0]-m[0])**2+4*(P[k][1]-m[1])**2+2*(P[k][2]-m[2])**2))
print("const unsigned char cm[256]={"+",".join(map(str,o))+"};")
