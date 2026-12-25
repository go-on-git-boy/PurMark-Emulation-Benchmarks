# grey.py P : what the Game Boy's four greys need apart from the colour pictures: the curtain's folds in black
import numpy as np,sys
p=sys.argv[1]; a=np.fromfile(f"f{'g3' if p=='3' else p}.raw",np.uint8).reshape(-1,144,160,3)
if p=='2': a[(a==(102,9,20)).all(-1)]=(6,2,4)
a.tofile(f"h{p}.raw")
