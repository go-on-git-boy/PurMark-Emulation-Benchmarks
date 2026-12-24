# zip.py IN OUT : the same archive with one fixed date
import sys, zipfile
a, b = zipfile.ZipFile(sys.argv[1]), zipfile.ZipFile(sys.argv[2], "w", zipfile.ZIP_DEFLATED)
for n in sorted(a.namelist(), reverse=True):
    b.writestr(zipfile.ZipInfo(n, (2026, 12, 24, 0, 0, 0)), a.read(n), zipfile.ZIP_DEFLATED)
b.close()
