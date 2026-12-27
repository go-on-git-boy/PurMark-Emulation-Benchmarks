"""left.py REPOSITORY : which benchmarks still have the old look. One line for each group"""
import sys,os,re,glob
R=sys.argv[1]
for g in ('consoles','handhelds','computers','arcade','engines'):
    D=[d for d in sorted(glob.glob(f'{R}/{g}/*')) if os.path.exists(d+'/README.md')]; new=[os.path.basename(d) for d in D if re.search(r'same show as|new look of PurMark',open(d+'/README.md').read())]; old=[os.path.basename(d) for d in D if os.path.basename(d) not in new]; print(f"{g}: {len(new)} of {len(D)} done. Left: {' '.join(old)}")
