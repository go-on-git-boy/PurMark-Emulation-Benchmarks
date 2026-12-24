# gen.py > data.h : the table of angles, by formula
import math
print("/* made by gen.py */\nstatic const short sint[1280]={"+",".join(str(round(4096*math.sin(i*math.pi/512))) for i in range(1280))+"};")
