# blorb.py OUT PROGRAM(.z5 or .ulx) FOLDER [pictures] : packs the program with sounds 3 to 8 and pictures into a Blorb file
import sys,struct,glob,os
o,p,d=sys.argv[1:4]; R=[]; P=open(p,'rb').read(); R.append((b'Exec',0,b'GLUL' if P[:4]==b'Glul' else b'ZCOD',P))
if P[:4]==b'Glul':
    for i,n in enumerate(("m1","m2","m3","m4","boom","hit")): R.append((b'Snd ',3+i,b'OGGV',open(f"{d}/{n}.ogg",'rb').read()))
else:
    for i in range(4): R.append((b'Snd ',3+i,b'FORM',open(f"{d}/m{i+1}.aif",'rb').read()[8:]))
for f in sorted(glob.glob(d+"/p*.png")): R.append((b'Pict',int(os.path.basename(f)[1:-4]),b'PNG ',open(f,'rb').read()))
body=b''; idx=b''; pos=12+12+12*len(R)
for u,n,t,b in R: idx+=u+struct.pack('>II',n,pos+len(body)); body+=t+struct.pack('>I',len(b))+b+b'\0'*(len(b)&1)
c=b'IFRS'+b'RIdx'+struct.pack('>II',4+len(idx),len(R))+idx+body; open(o,'wb').write(b'FORM'+struct.pack('>I',len(c))+c)
