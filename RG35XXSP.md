# Results on the RG35XX SP

[Back to the main page](README.md) · [Faster cores](https://github.com/go-on-git-boy/h700-core-pack)

Measured with these games on an Anbernic RG35XX SP (Allwinner H700 at 1512 MHz, our own system). "Load" is the load of one processor core.
Compare only results of the same version.

- [Sped-up cores](#sped-up-cores)
- [Games with the usual cores](#games-with-the-usual-cores)
- [Original cores, to compare](#original-cores-to-compare)
- [About these runs](#about-these-runs)

## Sped-up cores

These cores are from our [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack), which also has the numbers of every scene.

| Game | Core and result | Load |
|---|---|---|
| [PSP](handhelds/psp/)<br>version 2 | PPSSPP (release 3)<br>score 983: WORLD, CROWD and EFFECTS 99, LOGIC 98 % | up to 98 % |
| [Nintendo 64](consoles/n64/)<br>version 3 | Mupen64Plus-Next (release 5)<br>score 994: WORLD 99, CROWD 99, EFFECTS 99, SPLIT 100 % | up to 81 % |
| [SNES](consoles/snes/)<br>version 2 | Snes9x<br>full speed: 42.2 seconds instead of 42 | up to 64 %, 48 % on average |
| [Game Boy Advance](handhelds/gba/)<br>version 2 | mGBA<br>full speed: 42.8 seconds instead of 42.2 | up to 55 %, 46 % on average |
| [Dreamcast](consoles/dreamcast/)<br>version 2 | Flycast (update 7)<br>score 989 of 1000, 29.2 to 30 of 30 pictures a second. 982 in a later run on battery | up to 88 % |
| [Neo Geo CD](consoles/neo-geo-cd/)<br>version 2 | NeoCD<br>full speed: 42.4 seconds instead of 42.3 | up to 27 % |
| [3DO](consoles/3do/)<br>version 1 | Opera<br>99 % speed | up to 51 % |
| [Atari Jaguar](consoles/jaguar/)<br>version 2 | Virtual Jaguar (release 2)<br>99 % speed | up to 89 % |
| [PC-FX](consoles/pcfx/)<br>version 2 | Beetle PC-FX (release 2)<br>98 % speed | up to 89 % |
| [CD-i](consoles/cdi/)<br>version 1 | CDi 2015<br>98 % speed | up to 61 % |
| [Doom engine](engines/doom/)<br>version 2 | PrBoom (release 2)<br>94 % speed: 48.1 seconds instead of 45.3 | up to 89 % |
| [PICO-8](engines/pico8/)<br>version 2 | FAKE-08 (release 2)<br>99 % speed: 42.2 seconds instead of 42 | up to 46 % |
| [Quake engine](engines/quake/)<br>version 1 | TyrQuake (release 2)<br>about 98 % speed: 42.7 seconds instead of 42 | up to 99 % |
| [Quake II engine](engines/quake2/)<br>version 1 | vitaQuakeII (release 3), 320 x 240<br>about 95 % speed: 44.0 seconds instead of 42 | up to 83 % |
| [Arduboy](handhelds/arduboy/)<br>version 1 | Arduous<br>99 % speed | at most 22 % |
| [Commander X16](computers/x16/)<br>version 1 | x16emu (release 2)<br>98 % speed | up to 79 % |
| [Apple II](computers/apple2/)<br>version 2 | AppleWin<br>98 % speed | at most 48 % |
| [BBC Micro](computers/bbc/)<br>version 2 | b2<br>100 % speed | at most 56 % |
| [Uzebox](consoles/uzebox/)<br>version 1 | Uzem<br>98 % speed | up to 47 % |
| [MicroW8](engines/microw8/)<br>version 2 | uw8<br>99 % speed | up to 74 % |
| [Dingoo A320](handhelds/dingoo-a320/)<br>version 2 | DingooEmu<br>99 % speed | up to 30 % |
| [P/ECE](handhelds/p-ece/)<br>version 2 | piece-emu<br>99 % speed | up to 24 % |
| [Cassette Vision](consoles/cassette-vision/)<br>version 1 | PD777<br>99 % speed | up to 21 % |
| [Commodore 128](computers/c64-c128/)<br>version 2 | VICE x128<br>99 % speed | up to 53 % |

<details>
<summary><b>Older versions of cores and games</b></summary>

| Game | Core and result | Load |
|---|---|---|
| [PSP](handhelds/psp/)<br>version 2 | PPSSPP (release 2)<br>score 851: WORLD 58, CROWD and EFFECTS 99, LOGIC 94 % | 79 to 89 % |
| [Nintendo 64](consoles/n64/)<br>version 2, same scenes as 1 | Mupen64Plus-Next<br>score 993, 29.7 of 30 pictures a second | 52 to 75 % |
| [Nintendo 64](consoles/n64/)<br>version 3 | Mupen64Plus-Next (release 4)<br>score 977: WORLD 99, CROWD 99, EFFECTS 94, SPLIT 98 % | up to 82 % |
| [Nintendo 64](consoles/n64/)<br>version 3 | Mupen64Plus-Next (release 3)<br>score 929: WORLD 97, CROWD 99, EFFECTS 94, SPLIT 82 % | up to 99 % |
| [Nintendo 64](consoles/n64/)<br>version 3 | Mupen64Plus-Next (release 2)<br>score 830: WORLD 88, CROWD 95, EFFECTS 84, SPLIT 68 % | 90 to 98 % |
| [Dreamcast](consoles/dreamcast/)<br>version 1 | Flycast<br>score 993 of 1000, 59.5 of 60 pictures a second | 41 % of one, 38 % of another |
| [Atari Jaguar](consoles/jaguar/)<br>version 2 | Virtual Jaguar (release 1)<br>about 91 % speed: FLIGHT 80, RACE and CROWD 99, BATTLE 84 to 86 % | 68 to 99 % |
| [PC-FX](consoles/pcfx/)<br>version 2 | Beetle PC-FX (release 1)<br>97 to 99 % speed | 57 to 95 % |
| [Doom engine](engines/doom/)<br>version 2 | PrBoom (release 1)<br>94 % speed: 48.1 seconds instead of 45.3 | up to 99 % |
| [PICO-8](engines/pico8/)<br>version 2 | FAKE-08 (release 1)<br>98 % speed: 42.7 seconds instead of 42 | up to 47 % |
| [Quake engine](engines/quake/)<br>version 1 | TyrQuake (release 1)<br>about 98 % speed | up to 99 % |
| [Quake II engine](engines/quake2/)<br>version 1 | vitaQuakeII (releases 1 and 2 alike), 320 x 240<br>about 92 % speed, FLIGHT about 80 to 82 % | up to 100 % |
| [Commander X16](computers/x16/)<br>version 1 | x16emu (release 1)<br>97 to 100 % speed | 49 to 99 % |
| [Apple II](computers/apple2/)<br>version 1 | AppleWin<br>99 % speed | 53 to 55 % |
| [BBC Micro](computers/bbc/)<br>version 1 | b2<br>100 % speed | 51 to 56 % |
| [MicroW8](engines/microw8/)<br>version 1 | uw8<br>99 % speed | up to 33 % |
| [Commodore 128](computers/c64-c128/)<br>version 1 | VICE x128<br>full speed, "Restart" works | up to 53 % |

</details>

## Games with the usual cores

All with a noted time ran at 97 to 100 % speed, except the Sega Saturn, which is too slow.

The time from the first scene to the result page, taken from pictures to about half a second. The screen shows 59.5 pictures a second instead of 60,
which makes most runs about 0.4 seconds longer. The time of the Vectrex wasn't noted, only its right result page.

| Game | Core and result | Load |
|---|---|---|
| [32X](consoles/32x/)<br>version 1 | PicoDrive<br>42.5 seconds, full speed is 42.0 | 47 % |
| [Amiga](computers/amiga/)<br>version 2 | PUAE 2021<br>42.9 seconds, full speed is 42 | 49 % |
| [Amiga CD32](consoles/amiga-cd32/)<br>version 1 | PUAE 2021, with a free start program<br>44.1 seconds, full speed is 44 | 97 % |
| [Amiga CDTV](consoles/amiga-cdtv/)<br>version 1 | PUAE 2021, with a free start program<br>42.5 seconds, full speed is 42 | 44 % |
| [Amstrad CPC](computers/cpc/)<br>version 2 | Caprice32<br>42.3 seconds, full speed is 42 | 45 % |
| [APF MP1000](consoles/apf-mp1000/)<br>version 1 | MAME<br>43.5 seconds, full speed is 42 | 38 % |
| [Arcade](arcade/arcade/)<br>version 1 | FBNeo<br>42.8 seconds, full speed is 42 | 51 % |
| [Arcadia 2001](consoles/arcadia2001/)<br>version 1 | AmiArcadia<br>41.4 seconds, full speed is 42 | 31 % |
| [Atari 2600](consoles/atari2600/)<br>version 2 | Stella 2014<br>42.4 seconds, full speed is 42 | 22 % |
| [Atari 5200](consoles/atari5200/)<br>version 2 | a5200<br>42.3 seconds, full speed is 42 | 14 % |
| [Atari 7800](consoles/atari7800/)<br>version 2 | ProSystem<br>42.6 seconds, full speed is 42 | 32 % |
| [Atari Lynx](handhelds/atari-lynx/)<br>version 2 | Handy<br>42.4 seconds, full speed is 42.2 | 26 % |
| [Bally Astrocade](consoles/astrocade/)<br>version 1 | MAME<br>42.9 seconds, full speed is 42 | 99 % |
| [Casio Loopy](consoles/casio-loopy/)<br>version 1 | Gloopy<br>42.6 seconds, full speed is 42.2 | 63 % |
| [Casio PV-1000](consoles/pv-1000/)<br>version 1 | MAME<br>43.1 seconds, full speed is 42.5 | 41 % |
| [Channel F](consoles/channelf/)<br>version 1 | FreeChaF<br>42.2 seconds, full speed is 42 | 7 % |
| [ColecoVision](consoles/colecovision/)<br>version 2 | not noted, with our own start program<br>42.7 seconds, full speed is 42 | 29 % |
| [Commodore 64](computers/c64-c128/)<br>version 2 | VICE x64<br>42.2 seconds, full speed is 42 | 37 % |
| [Commodore PET](computers/pet/)<br>version 2 | VICE xpet<br>42.3 seconds, full speed is 42 | 34 % |
| [Commodore Plus/4](computers/plus4/)<br>version 2 | VICE xplus4<br>43.2 seconds, full speed is 42 | 34 % |
| [Commodore VIC-20](computers/vic20/)<br>version 2 | VICE xvic<br>42.2 seconds, full speed is 42 | 37 % |
| [CreatiVision](consoles/creativision/)<br>version 2 | JollyCV, with our fix and a speed repair ([its page](consoles/creativision/) says more)<br>41.8 seconds, full speed is 42 | 36 % |
| [Entex Adventure Vision](consoles/adventure-vision/)<br>version 1 | MAME<br>42.5 seconds, full speed is 42 | 60 % |
| [Game Boy](handhelds/gb/)<br>version 2 | Gambatte<br>42.5 seconds, full speed is 42.2 | 19 % |
| [Game Boy Advance](handhelds/gba/)<br>version 2 | most likely mGBA (not noted)<br>42.6 seconds, full speed is 42.2 | 64 % |
| [Game Boy Color](handhelds/gbc/)<br>version 1 | Gambatte<br>42.6 seconds, full speed is 42.2 | 29 % |
| [Game Gear](handhelds/gg/)<br>version 2 | PicoDrive<br>42.6 seconds, full speed is 42.2 | 10 % |
| [GameTank](consoles/gametank/)<br>version 2 | GameTank<br>41.8 seconds, full speed is 42 | 28 % |
| [Genesis](consoles/genesis/)<br>version 2 | PicoDrive<br>42.4 seconds, full speed is 42 | 37 % |
| [Intellivision](consoles/intellivision/)<br>version 2 | FreeIntv, with our own start program<br>42.6 seconds, full speed is 42 | 13 % |
| [Interton VC 4000](consoles/vc4000/)<br>version 1 | MAME<br>41.7 seconds, full speed is 42 | 35 % |
| [LJN VideoArt](consoles/videoart/)<br>version 1 | MAME<br>42.8 seconds, full speed is 42. It starts only two times in three | 100 % |
| [Master System](consoles/sms/)<br>version 2 | PicoDrive<br>42.4 seconds, full speed is 42.2 | 14 % |
| [MSX](computers/msx/)<br>version 2 | blueMSX, with C-BIOS<br>42.9 seconds, full speed is 42 | 24 % |
| [My Vision](consoles/my-vision/)<br>version 1 | JollyCV<br>43.2 seconds, full speed is 42.2 | 22 % |
| [Neo Geo AES](consoles/neo-geo/)<br>version 1 | Geolith, with our own start files<br>42.6 seconds, full speed is 42.3 | 77 % |
| [Neo Geo Pocket](handhelds/neo-geo-pocket/)<br>version 2 | RACE<br>42.5 seconds, full speed is 42.2 | 27 % |
| [Neo Geo Pocket Color](handhelds/neo-geo-pocket-color/)<br>version 2 | RACE<br>42.4 seconds, full speed is 42.2 | 27 % |
| [NES](consoles/nes/)<br>version 2 | FCEUmm<br>42.6 seconds, full speed is 41.9 | 22 % |
| [Odyssey 2](consoles/odyssey2/)<br>version 2 | O2EM, with our own start program<br>42.1 seconds, full speed is 42 | 14 % |
| [PICO-8, without FLIGHT](engines/pico8/)<br>version 1 | FAKE-08<br>31.2 seconds, full speed is 31.5 | 36 % |
| [Playdia](consoles/playdia/)<br>version 1 | PlaydiaEmu<br>about 42 seconds, full speed is 42 | 12 % |
| [PlayStation](consoles/ps1/)<br>version 3 | PCSX ReARMed<br>42.6 seconds, full speed is 42 | 37 % |
| [Pokemon mini](handhelds/pokemon-mini/)<br>version 2 | PokeMini<br>42.3 seconds, full speed is 42 | 22 % |
| [RCA Studio II](consoles/studio2/)<br>version 1 | MAME<br>42.8 seconds, full speed is 42.4 | 37 % |
| [Sega CD](consoles/sega-cd/)<br>version 1 | PicoDrive<br>42.9 seconds, full speed is 42.1 | 38 % |
| [Sega Pico](consoles/sega-pico/)<br>version 1 | PicoDrive<br>42.2 seconds, full speed is 42 | 31 % |
| [Sega Saturn](consoles/saturn/)<br>version 1 | YabaSanshiro, our own trial build<br>**too slow, 57 % speed**: 73.3 seconds, full speed is 42 | 87 % |
| [SG-1000](consoles/sg1000/)<br>version 2 | PicoDrive<br>42.6 seconds, full speed is 42.2 | 13 % |
| [SNES](consoles/snes/)<br>version 2 | Snes9x<br>42.4 seconds, full speed is 42 | 72 % |
| [Super Cassette Vision](consoles/super-cassette-vision/)<br>version 1 | EmuSCV<br>full speed, the seconds weren't noted | 16 % |
| [Super Game Boy](consoles/sgb/)<br>version 1 | mGBA<br>44.0 seconds, full speed is 42.8 | 30 % |
| [SuperGrafx](consoles/supergrafx/)<br>version 2 | Beetle SuperGrafx<br>42.1 seconds, full speed is 42.2 | 24 % |
| [TurboGrafx-16](consoles/turbografx-16/)<br>version 2 | Beetle PCE Fast<br>42.2 seconds, full speed is 42.2 | 26 % |
| [TurboGrafx-CD](consoles/turbografx-cd/)<br>version 1 | Beetle PCE Fast<br>42.7 seconds, full speed is 42.2 | 41 % |
| [TV Boy](consoles/tv-boy/)<br>version 1 | MAME<br>42.2 seconds, full speed is 42 | 86 % |
| [Vectrex](consoles/vectrex/)<br>version 2 | VecX<br>time not noted, full speed is 42 | 19 % |
| [VideoBrain](consoles/videobrain/)<br>version 1 | MAME<br>43.0 seconds, full speed is 42.6 | 55 % |
| [Videopac+ G7400](consoles/videopac-plus/)<br>version 1 | O2EM, with our own start program<br>42.3 seconds, full speed is 42 | 19 % |
| [Virtual Boy](handhelds/virtual-boy/)<br>version 2 | Beetle VB<br>41.8 seconds, full speed is 41.8 | 49 % |
| [WonderSwan](handhelds/wonderswan/)<br>version 2 | Beetle WonderSwan<br>42.1 seconds, full speed is 41.7 | 40 % |
| [WonderSwan Color](handhelds/wonderswan-color/)<br>version 2 | Beetle WonderSwan<br>42.6 seconds, full speed is 41.7 | 42 % |

## Original cores, to compare

| Game | Core and result | Load |
|---|---|---|
| [PSP](handhelds/psp/)<br>version 1 | PPSSPP, original<br>score 995, 59.2 to 60 of 60 pictures a second | 57 to 72 % of one, 36 to 46 % of another |
| [PSP](handhelds/psp/)<br>version 2 | PPSSPP, before our work, with our own player<br>score 755: 30.0, 51.0, 53.8 and 51.0 of 60 pictures a second | up to 100 % |
| [Nintendo 64](consoles/n64/)<br>version 1 | Mupen64Plus-Next, original<br>score 639, 18 to 20 of 30 pictures a second | 41 to 53 % |
| [Nintendo 64](consoles/n64/)<br>version 3 | Mupen64Plus-Next, before our work, with our own player<br>score 442: WORLD 46, CROWD 50, EFFECTS 42, SPLIT 39 % | not measured |
| [SNES](consoles/snes/)<br>version 2 | Snes9x, usual core, a second run<br>98 % speed: 42.7 seconds instead of 42 | up to 70 %, 53 % on average |
| [Game Boy Advance](handhelds/gba/)<br>version 2 | mGBA, usual core, a second run<br>full speed: 42.2 seconds, as it should be | up to 59 %, 47 % on average |
| [Dreamcast](consoles/dreamcast/)<br>version 2 | Flycast, original, with our own player<br>score 738: 66, 68, 84 and 78 % speed, 19.8 to 25.2 of 30 pictures a second | up to 77 % |
| [Doom engine](engines/doom/)<br>version 2 | PrBoom, usual core<br>65 % speed: 70.2 seconds instead of 45.3 | not measured |
| [PICO-8](engines/pico8/)<br>version 2 | FAKE-08, usual core<br>76 % speed: 55.1 seconds instead of 42 | up to 57 % |
| [Commodore 128](computers/c64-c128/)<br>version 1 | VICE, original<br>full speed, but "Restart" breaks the game | at most 92 % |

## About these runs

Every check number that was read was right. The one of the Videopac+ wasn't read, and the Playdia game has none. The Quake II and Doom games show none, but the counts that the Doom game shows were right. **Nobody listened to the sound in these runs.** The other games haven't been run on the handheld yet.
