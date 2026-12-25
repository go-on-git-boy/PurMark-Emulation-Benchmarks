# draw2650.py : prints the tables for draw2650.asm. H lines, buf at the beginning of 256 bytes
import sys
def t(n,v): return "".join((n+":" if i==0 else "")+"\tDB\t"+",".join(map(str,v[i:i+20]))+"\n" for i in range(0,len(v),20))
def tables(H):
    o="rowh:"+"".join("\tDB\t"+",".join(f"v.buf/256+{y>>5}" for y in range(i,min(H,i+16)))+"\n" for i in range(0,H,16))
    return o+t("rowl",[y*8&255 for y in range(H)])+t("x8",[x>>3 for x in range(64)])+t("bt",[128>>(x&7) for x in range(64)])+t("lm",[255>>x for x in range(8)])+t("rm",[255<<(7-x)&255 for x in range(8)])+t("pc",[0,0xAA,0x55,0xFF])+t("dh",[0]+[2048//s>>8 for s in range(1,64)])+t("dl",[0]+[2048//s&255 for s in range(1,64)])+t("rb",[1<<x for x in range(8)])
if __name__=="__main__": print(tables(int(sys.argv[1])))
