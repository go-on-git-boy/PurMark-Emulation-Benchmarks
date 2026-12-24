# zip.py FOLDER OUT.zip : packs the start files, the same way every time
import sys,os,zipfile
with zipfile.ZipFile(sys.argv[2],"w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for n in ("bios7.bin","bios9.bin","dsi_bios7.bin","dsi_bios9.bin","dsi_firmware.bin","dsi_nand.bin"):
        i=zipfile.ZipInfo(n,(2025,1,1,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16
        with open(os.path.join(sys.argv[1],n),"rb") as f, z.open(i,"w") as o:
            while b:=f.read(1<<20): o.write(b)
