# list.py FRAMES : finds the pictures of the run that are new, and the dark ones between the scenes
import hashlib,glob,re,json,sys
F=sorted((int(re.findall(r'-(\d+)\.',f)[0]),f) for f in glob.glob(sys.argv[1]+'/vi-*.ppm')); L=[]; p=None
for i,f in F:
    d=open(f,'rb').read(); h=hashlib.md5(d).digest()
    if h!=p: L.append((i,max(d[-60000:])<3)); p=h
print(len(F),len(L),[(k,L[k][0]) for k in range(len(L)) if L[k][1]]); json.dump(L,open(sys.argv[1]+'/u.json','w'))
