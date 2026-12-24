import sys,struct
d=open(sys.argv[1],'rb').read(); a,n=struct.unpack('<II',d[2080:2088]); open(sys.argv[2],'wb').write(d[a*2048:(a+n)*2048].rstrip(b'\0')+b'\0'*4)
