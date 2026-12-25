# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing. Needs z88dk
import os,sys,subprocess
H=os.path.dirname(os.path.abspath(__file__))
subprocess.check_call([sys.executable,[p for p in (H+"/../common80/heathrom.py",H+"/../../common80/heathrom.py") if os.path.exists(p)][0],sys.argv[1],"H89"])
