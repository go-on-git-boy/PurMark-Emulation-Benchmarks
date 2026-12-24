"""names.py: names and places the engine asks for"""
FILES={ # every name the engine looks for; it does not start if one is missing
'data/*.pbm':'''Arms ArmsImage bk0 bkBlack bkBlue bkFall bkFog bkGard bkGray bkGreen bkMaze bkMoon bkRed bkWater Bullet Caret casts Face Fade ItemImage Loading MyChar StageImage TextBox Title'''.split(),
'data/*.tsc':'''ArmsItem Credit Head StageSelect'''.split(),
'data/Npc/*.pbm':'''Npc0 NpcAlmo1 NpcAlmo2 NpcBallos NpcBllg NpcCemet NpcCent NpcCurly NpcDark NpcDr NpcEggs1 NpcEggs2 NpcFrog NpcGuest NpcHell NpcHeri NpcIronH NpcIsland NpcKings NpcMaze NpcMiza
NpcMoon NpcOmg NpcPlant NpcPress NpcPriest NpcRavil NpcRed NpcRegu NpcSand NpcStream NpcSym NpcToro NpcTwinD NpcWeed NpcX'''.split(),
'data/*.tbl':'''npc'''.split(),
'data/*.sif':'''sprites'''.split(),
'data/Stage/*.pxa':'''0 Almond Barr Cave Cent EggIn Eggs EggX Fall Gard Hell Jail Labo Maze Mimi Oside Pens River Sand Shelt Store Weed White'''.split(),
'data/Stage/*.pxe':'''0 555 Almond Ballo1 Ballo2 Barr Blcny1 Blcny2 Cave Cemet Cent CentW Chako Clock Comu Cthu Cthu2 Curly CurlyS Dark Drain EgEnd1 EgEnd2 Egg1 Egg6 EggR EggR2 Eggs Eggs2 EggX EggX2
e_Blcn e_Ceme e_Jenk e_Labo e_Malc e_Maze e_Sky Fall Frog Gard Hell1 Hell2 Hell3 Hell4 Hell42 Island Itoh Jail1 Jail2 Jenka1 Jenka2 Kings Little Lounge Malco Mapi MazeA MazeB MazeD
MazeH MazeI MazeM MazeO MazeS MazeW MiBox Mimi Momo New Oside Ostep Pens1 Pens2 Pixel Plant Pole Pool Prefa1 Prefa2 Priso1 Priso2 Ring1 Ring2 Ring3 River Sand SandE Santa Shelt
Start Statue Stream Weed WeedB WeedD WeedS'''.split(),
'data/Stage/*.pxm':'''0 Almond Ballo1 Ballo2 Barr Blcny1 Blcny2 Cave Cemet Cent CentW Chako Clock Comu Cook Cthu Cthu2 Curly CurlyS Dark Drain EgEnd1 EgEnd2 Egg1 Egg6 EggR EggR2 Eggs Eggs2 EggX EggX2
e_Blcn e_Ceme e_Jenk e_Labo e_Malc e_Maze e_Sky Fall Frog Gard Hell1 Hell2 Hell3 Hell4 Hell42 Island Itoh Jail1 Jail2 Jenka1 Jenka2 Kings Little Lounge Malco Mapi MazeA MazeB MazeD
MazeH MazeI MazeM MazeO MazeS MazeW MiBox Mimi Momo Oside Ostep Pens1 Pens2 Pixel Plant Pole Pool Prefa1 Prefa2 Priso1 Priso2 Ring1 Ring2 Ring3 River Sand SandE Santa Shelt Start
Statue Stream Weed WeedB WeedD WeedS'''.split(),
'data/Stage/*.tsc':'''0 Almond Ballo1 Ballo2 Barr Blcny1 Blcny2 Cave Cemet Cent CentW Chako Clock Comu Cthu Cthu2 Curly CurlyS Dark Drain EgEnd1 EgEnd2 Egg1 Egg6 EggR EggR2 Eggs Eggs2 EggX EggX2 e_Blcn
e_Ceme e_Jenk e_Labo e_Malc e_Maze e_Sky Fall Frog Gard Hell1 Hell2 Hell3 Hell4 Hell42 Island Itoh Jail1 Jail2 Jenka1 Jenka2 Kings Little Lounge Malco Mapi MazeA MazeB MazeD MazeH
MazeI MazeM MazeO MazeS MazeW MiBox Mimi Momo Oside Ostep Pens1 Pens2 Pixel Plant Pole Pool Prefa1 Prefa2 Priso1 Priso2 Ring1 Ring2 Ring3 River Sand SandE Santa Shelt Start Statue
Stream Weed WeedB WeedD WeedS'''.split(),
'data/Stage/*.pbm':'''Prt0 PrtAlmond PrtBarr PrtCave PrtCent PrtEggIn PrtEggs PrtEggX PrtFall PrtGard PrtHell PrtJail PrtLabo PrtMaze PrtMimi PrtOside PrtPens PrtRiver PrtSand PrtStore PrtWeed PrtWhite'''.split(),
}
RECT={ # name: (sheet, width, height, [[place in the sheet for each side] for each step]) as the engine cuts them out
'HELICOPTER':('Npc/NpcHeri.pbm',128,64,[[(0,64),(0,0)]]),
'HELICOPTER_BLADE_1':('Npc/NpcHeri.pbm',112,16,[[(128,0)],[(128,16)],[(128,32)],[(128,16)]]),
'HELICOPTER_BLADE_2':('Npc/NpcHeri.pbm',72,16,[[(244,0)],[(244,16)],[(244,32)],[(244,16)]]),
'CLOUD_1':('Stage/PrtFall.pbm',212,64,[[(0,0)]]),
'CLOUD_2':('Stage/PrtFall.pbm',112,32,[[(32,64)]]),
'CLOUD_3':('Stage/PrtFall.pbm',72,32,[[(32,96)]]),
'CLOUD_4':('Stage/PrtFall.pbm',40,32,[[(103,96)]]),
'MOTORBIKE':('Npc/NpcRegu.pbm',32,16,[[(224,80),(224,64)]]),
'MOTORBIKE_MOUNTED':('Npc/NpcRegu.pbm',32,28,[[(288,66),(256,66)]]),
'SKY_DRAGON':('Npc/NpcRegu.pbm',40,36,[[(160,152)],[(200,152)],[(240,112)],[(280,112)]]),
'CORE_FRONT':('Npc/NpcAlmo1.pbm',72,111,[[(0,0),(0,0)],[(0,112),(0,112)],[(160,0),(160,0)]]),
'CORE_BACK':('Npc/NpcAlmo1.pbm',82,111,[[(72,0),(56,96)],[(72,112),(184,96)]]),
'MINICORE':('Npc/NpcAlmo1.pbm',62,40,[[(256,0),(256,0)],[(256,40),(256,40)],[(256,80),(256,80)]]),
'MINICORE_SHOT':('Npc/NpcAlmo1.pbm',16,16,[[(0,224)],[(16,224)],[(32,224)]]),
'IRONH_BRICK':('Stage/PrtRiver.pbm',16,16,[[(112,0),(112,0)],[(128,0),(128,0)],[(144,0),(144,0)],[(112,16),(112,16)],[(128,16),(128,16)],[(144,16),(144,16)],[(112,32),(112,32)],[(128,32),(128,32)],[(144,32),(144,32)]]),
'IRONH_BIGBRICK':('Stage/PrtRiver.pbm',32,32,[[(0,64),(0,64)]]),
'IKACHAN':('Npc/NpcStream.pbm',16,16,[[(0,16),(112,64)],[(16,16),(128,64)],[(31,16),(128,64)]]),
'DOCTOR_SHOT':('Npc/NpcDr.pbm',16,16,[[(288,0)],[(288,16)],[(288,32)],[(288,48)]]),
'SMOKE_CLOUD':('Npc/NpcSym.pbm',16,16,[[(16,0)],[(32,0)],[(49,0)],[(64,0)],[(80,0)],[(96,0)],[(113,0)]]),
'FIREPLACE':('Npc/NpcSym.pbm',16,16,[[(128,64)],[(144,64)],[(160,64)],[(175,64)]]),
'MIMIGA_FARMER':('Npc/NpcGuest.pbm',16,16,[[(0,80),(0,64)],[(16,80),(16,64)],[(32,80),(32,64)],[(0,80),(0,64)],[(48,80),(48,64)],[(0,80),(0,64)]]),
'BEHEMOTH':('Npc/NpcEggs1.pbm',32,24,[[(32,24),(32,0)],[(0,24),(0,0)],[(32,24),(32,0)],[(64,24),(64,0)],[(96,24),(96,0)],[(128,24),(128,0)],[(160,24),(160,0)]]),
'BAT':('Npc/NpcWeed.pbm',16,16,[[(0,96),(0,80)],[(16,96),(16,80)],[(32,96),(32,80)],[(48,96),(48,80)],[(64,96),(64,80)],[(80,96),(80,80)]]),
'TITLE':('Title.pbm',140,32,[[(0,0)]]),
'FACES':('Face.pbm',48,48,[[(0,0)],[(48,0)],[(96,0)],[(144,0)],[(192,0)],[(240,0)],[(0,48)],[(48,48)],[(96,48)],[(144,48)],[(192,48)],[(240,48)],[(0,96)],[(48,96)],[(96,96)],[(144,96)],[(192,96)],[(240,96)],[(0,144)],[(48,144)],[(96,144)],[(144,144)],[(192,144)],[(240,144)],[(0,192)],[(48,192)],[(96,192)],[(144,192)],[(192,192)],[(240,192)]]),
'FADE_DIAMOND':('Fade.pbm',16,16,[[(0,0)],[(16,0)],[(32,0)],[(48,0)],[(64,0)],[(80,0)],[(96,0)],[(112,0)],[(128,0)],[(144,0)],[(160,0)],[(176,0)],[(192,0)],[(208,0)],[(224,0)],[(240,0)]]),
'SMOKETRAIL':('Caret.pbm',8,8,[[(56,0)],[(64,0)],[(72,0)],[(80,0)],[(88,0)],[(96,0)],[(104,0)]]),
'BOOMFLASH':('Caret.pbm',32,32,[[(112,0)],[(144,0)]]),
'FISHY':('Caret.pbm',14,14,[[(1,33)],[(17,33)],[(33,33)],[(49,33)]]),
}
