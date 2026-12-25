# art.py : turns drawings of letters into the bytes the chip wants
def by(v): return "".join("\t.byte "+",".join(str(int(x)&255) for x in v[i:i+24])+"\n" for i in range(0,len(v),24))
def tab(n,v): return f"{n}:\n"+by(v)
def spr(rows,on="#",x=0): return [sum(1<<(7-i) for i in range(8) if (r+" "*99)[x+i] in on) for r in rows]
def up(v): return list(v)[::-1]       # the chip's rows are counted from the bottom
def pfbits(b): # 20 squares, left half: PF0 PF1 PF2
    b=[1 if v else 0 for v in b]; return (sum(b[i]<<(4+i) for i in range(4)),sum(b[4+i]<<(7-i) for i in range(8)),sum(b[12+i]<<i for i in range(8)))
def half(w,holes=()): # w squares to each side of the middle, holes counted from the middle
    return [1 if (19-i)<w and (19-i) not in holes else 0 for i in range(20)]
CAT=["#......#","##....##","########","#.####.#","#..##..#","########","###..###",".######.",".#.##.#.","..####.."]
CAT2=["#......#","##....##","########","########","#..##..#","########","###..###","##....##",".##..##.","..####.."]
