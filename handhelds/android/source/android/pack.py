# pack.py FOLDER OUT.apk : the same file every time
import sys,os,zipfile
r,o=sys.argv[1:]; z=zipfile.ZipFile(o,"w",zipfile.ZIP_DEFLATED);
for d,_,f in sorted(os.walk(r)):
    for n in sorted(f):
        p=os.path.join(d,n); i=zipfile.ZipInfo(os.path.relpath(p,r),(2008,9,23,0,0,0)); i.external_attr=0o100644<<16; i.compress_type=zipfile.ZIP_DEFLATED; z.writestr(i,open(p,"rb").read())
z.close()
