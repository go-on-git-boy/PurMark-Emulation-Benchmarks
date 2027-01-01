# Results on the RG35XX SP

[Back to the main page](README.md) · [Faster cores](https://github.com/go-on-git-boy/h700-core-pack)

Measured with these games on an Anbernic RG35XX SP (Allwinner H700 at 1512 MHz, our own system). "Load" is the load of one processor core.
Compare only results of the same version.
† = run on the evening of 2026-12-27 with performance mode on (processor fixed at 1512 MHz).
‡ = run in the night of 2026-12-27 to 28.
§ = run on 2026-12-29 on the charger with the processor fixed at 1512 MHz. The speed is the pictures a second that the core delivered, not timed with a watch; the handheld's screen shows 59.5 a second.

- [Sped-up cores](#sped-up-cores)
- Games with the usual cores: [consoles](#home-consoles), [handhelds and calculators](#handhelds-and-calculators), [computers](#home-computers), [arcade](#arcade), [engines](#game-engines)
- [Tried, but it doesn't work](#tried-but-it-doesnt-work)
- [Original cores, to compare](#original-cores-to-compare)
- [About these runs](#about-these-runs)

## Sped-up cores

These cores are from our [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack), which also has the numbers of every scene.

| Game | Core and result | Load |
|---|---|---|
| [SNES](consoles/snes/)<br>version 4 | Snes9x<br>full speed, right check number, 60 pictures a second | 46&nbsp;% † |
| [Game Boy Advance](handhelds/gba/)<br>version 4 | mGBA<br>full speed, right check number, 60 pictures a second | 48&nbsp;% † |
| [PSP](handhelds/psp/)<br>version 4 | PPSSPP (release 3)<br>score 978 of 1000, 56.5 to 60 pictures a second, right check number | not noted ‡ |
| [Nintendo 64](consoles/n64/)<br>version 5 | Mupen64Plus-Next (release 8), "Split Driver: Run Ahead" on<br>**about two thirds speed**: score 695 of 1000 (626 with Run Ahead off), right check number | not noted § |
| [Dreamcast](consoles/dreamcast/)<br>version 3 | Flycast<br>score 993 of 1000, 59 to 60 pictures a second, right check number | not noted ‡ |
| [Neo Geo CD](consoles/neo-geo-cd/version-2/)<br>version 2 | NeoCD<br>full speed: 42.4 seconds instead of 42.3 | up to 27&nbsp;% |
| [3DO](consoles/3do/)<br>version 1 | Opera<br>99&nbsp;% speed | up to 51&nbsp;% |
| [Atari Jaguar](consoles/jaguar/)<br>version 2 | Virtual Jaguar (release 2)<br>99&nbsp;% speed | up to 89&nbsp;% |
| [PC-FX](consoles/pcfx/version-2/)<br>version 2 | Beetle PC-FX (release 2)<br>98&nbsp;% speed | up to 89&nbsp;% |
| [CD-i](consoles/cdi/version-1/)<br>version 1 | CDi 2015<br>98&nbsp;% speed | up to 61&nbsp;% |
| [Doom engine](engines/doom/)<br>version 2 | PrBoom (release 2)<br>94&nbsp;% speed: 48.1 seconds instead of 45.3 | up to 89&nbsp;% |
| [PICO-8](engines/pico8/)<br>version 2 | FAKE-08 (release 2)<br>99&nbsp;% speed: 42.2 seconds instead of 42 | up to 46&nbsp;% |
| [Quake engine](engines/quake/)<br>version 1 | TyrQuake (release 2)<br>about 98&nbsp;% speed: 42.7 seconds instead of 42 | up to 99&nbsp;% |
| [Quake II engine](engines/quake2/)<br>version 1 | vitaQuakeII (release 3), 320 x 240<br>about 97&nbsp;% speed: 44.0 seconds instead of 42.8 | up to 83&nbsp;% |
| [Arduboy](handhelds/arduboy/version-1/)<br>version 1 | Arduous<br>99&nbsp;% speed | at most 22&nbsp;% |
| [Commander X16](computers/x16/)<br>version 1 | x16emu (release 2)<br>98&nbsp;% speed | up to 79&nbsp;% |
| [Apple II](computers/apple2/)<br>version 2 | AppleWin<br>98&nbsp;% speed | at most 48&nbsp;% |
| [BBC Micro](computers/bbc/)<br>version 2 | b2<br>100&nbsp;% speed | at most 56&nbsp;% |
| [Uzebox](consoles/uzebox/)<br>version 1 | Uzem<br>98&nbsp;% speed | up to 47&nbsp;% |
| [MicroW8](engines/microw8/)<br>version 2 | uw8<br>99&nbsp;% speed | up to 74&nbsp;% |
| [Dingoo A320](handhelds/dingoo-a320/version-2/)<br>version 2 | DingooEmu<br>99&nbsp;% speed | up to 30&nbsp;% |
| [P/ECE](handhelds/p-ece/version-2/)<br>version 2 | piece-emu<br>99&nbsp;% speed | up to 24&nbsp;% |
| [Cassette Vision](consoles/cassette-vision/)<br>version 2 | PD777 (our faster one)<br>full speed, right check number, 59.5 pictures a second | 20&nbsp;% § |
| [Sega Saturn](consoles/saturn/)<br>version 2 | YabaSanshiro<br>**too slow, about 34&nbsp;% speed**: about 126 seconds, full speed is 42. Timed from the progress bar; check number not read | 96&nbsp;% † |
| [Philips P2000T](computers/p2000t/)<br>version 2 | M2000<br>full speed: 41.7 seconds instead of 42. The original calculates wrong, this one right | up to 12&nbsp;% |
| [Commodore 128](computers/c64-c128/)<br>version 2 | VICE x128<br>99&nbsp;% speed | up to 53&nbsp;% |
| [TIC-80](engines/tic80/)<br>version 2 | TIC-80, our faster one<br>42.5 of 42 seconds | average 43&nbsp;% |
| [WASM-4](engines/wasm4/)<br>version 2 | WASM-4, our faster one<br>42.3 of 42 seconds | average 14&nbsp;% |
| [LaserActive](consoles/laseractive/version-1/)<br>version 1 | Geargrafx<br>full speed, right check number | not noted ‡ |
| [V.Smile](consoles/v-smile/)<br>version 1 | veesem<br>full speed, right check number | not noted ‡ |
| [HyperScan](consoles/hyperscan/version-1/)<br>version 1 | our faster core (not in the pack yet)<br>full speed, right check number | not noted ‡ |
| [Vircon32](engines/vircon32/version-1/)<br>version 1. Version 2 has not been tried | our core (not in the pack yet)<br>full speed, right check number | not noted ‡ |

<details>
<summary><b>Older versions of cores and games</b></summary>

| Game | Core and result | Load |
|---|---|---|
| [PSP](handhelds/psp/)<br>version 2 | PPSSPP (release 2)<br>score 851: WORLD 58, CROWD and EFFECTS 99, LOGIC 94&nbsp;% | 79 to 89&nbsp;% |
| [Nintendo 64](consoles/n64/)<br>version 2, same scenes as 1 | Mupen64Plus-Next<br>score 993, 29.7 of 30 pictures a second | 52 to 75&nbsp;% |
| [Nintendo 64](consoles/n64/)<br>version 3 | Mupen64Plus-Next (release 4)<br>score 977: WORLD 99, CROWD 99, EFFECTS 94, SPLIT 98&nbsp;% | up to 82&nbsp;% |
| [Nintendo 64](consoles/n64/)<br>version 3 | Mupen64Plus-Next (release 3)<br>score 929: WORLD 97, CROWD 99, EFFECTS 94, SPLIT 82&nbsp;% | up to 99&nbsp;% |
| [Nintendo 64](consoles/n64/)<br>version 3 | Mupen64Plus-Next (release 2)<br>score 830: WORLD 88, CROWD 95, EFFECTS 84, SPLIT 68&nbsp;% | 90 to 98&nbsp;% |
| [Sega Saturn](consoles/saturn/)<br>version 1 | YabaSanshiro (first trial)<br>too slow, 57&nbsp;% speed: 73.3 seconds, full speed is 42 | up to 87&nbsp;% |
| [Dreamcast](consoles/dreamcast/)<br>version 1 | Flycast<br>score 993 of 1000, 59.5 of 60 pictures a second | 41&nbsp;% of one, 38&nbsp;% of another |
| [Atari Jaguar](consoles/jaguar/)<br>version 2 | Virtual Jaguar (release 1)<br>about 91&nbsp;% speed: FLIGHT 80, RACE and CROWD 99, BATTLE 84 to 86&nbsp;% | 68 to 99&nbsp;% |
| [PC-FX](consoles/pcfx/version-2/)<br>version 2 | Beetle PC-FX (release 1)<br>97 to 99&nbsp;% speed | 57 to 95&nbsp;% |
| [Doom engine](engines/doom/)<br>version 2 | PrBoom (release 1)<br>94&nbsp;% speed: 48.1 seconds instead of 45.3 | up to 99&nbsp;% |
| [PICO-8](engines/pico8/)<br>version 2 | FAKE-08 (release 1)<br>98&nbsp;% speed: 42.7 seconds instead of 42 | up to 47&nbsp;% |
| [Quake engine](engines/quake/)<br>version 1 | TyrQuake (release 1)<br>about 98&nbsp;% speed | up to 99&nbsp;% |
| [Quake II engine](engines/quake2/)<br>version 1 | vitaQuakeII (releases 1 and 2 alike), 320 x 240<br>about 94&nbsp;% speed, FLIGHT about 80 to 82&nbsp;% | up to 100&nbsp;% |
| [Commander X16](computers/x16/)<br>version 1 | x16emu (release 1)<br>97 to 100&nbsp;% speed | 49 to 99&nbsp;% |
| [Apple II](computers/apple2/)<br>version 1 | AppleWin<br>99&nbsp;% speed | 53 to 55&nbsp;% |
| [BBC Micro](computers/bbc/)<br>version 1 | b2<br>100&nbsp;% speed | 51 to 56&nbsp;% |
| [MicroW8](engines/microw8/)<br>version 1 | uw8<br>99&nbsp;% speed | up to 33&nbsp;% |
| [Commodore 128](computers/c64-c128/)<br>version 1 | VICE x128<br>full speed, "Restart" works | up to 53&nbsp;% |

</details>

## Games with the usual cores

"42.5 of 42 seconds" means: it took 42.5 seconds, at full speed it would be 42. This is the time from the first scene to the result page, taken from pictures to about half a second. The screen shows 59.5 pictures a second instead of 60,
which makes most runs about 0.4 seconds longer. **Too slow** means below 97&nbsp;% speed. Where no such mark stands, a noted time means 97 to 100&nbsp;%.

"Load" is the highest one of two seconds, or the average where it says so.

### Home consoles

| Game | Core and result | Load |
|---|---|---|
| [32X](consoles/32x/)<br>version 1 | PicoDrive<br>42.5 of 42 seconds | 47&nbsp;% |
| [Amiga CD32](consoles/amiga-cd32/version-1/)<br>version 1 | PUAE 2021, with a free start program<br>44.1 of 44 seconds | 97&nbsp;% |
| [Amiga CDTV](consoles/amiga-cdtv/version-1/)<br>version 1 | PUAE 2021, with a free start program<br>42.5 of 42 seconds | 44&nbsp;% |
| [APF MP1000](consoles/apf-mp1000/version-1/)<br>version 1 | MAME<br>43.5 of 42 seconds | 38&nbsp;% |
| [Arcadia 2001](consoles/arcadia2001/)<br>version 2 | AmiArcadia<br>full speed, right check number, 50 of 50 pictures a second | 29&nbsp;% § |
| [Atari 2600](consoles/atari2600/)<br>version 3 | Stella 2014<br>full speed, right check number, 60 pictures a second | not noted |
| [Atari 5200](consoles/atari5200/)<br>version 3 | a5200<br>right check number, no slowdown reported | 8&nbsp;% † |
| [Atari 7800](consoles/atari7800/)<br>version 3 | ProSystem<br>full speed, right check number, 60 pictures a second | not noted |
| [Bally Astrocade](consoles/astrocade/)<br>version 2 | MAME<br>full speed, right check number, 59.5 pictures a second | 58&nbsp;% § |
| [Bandai Super Vision 8000](consoles/super-vision-8000/)<br>version 1 | MAME<br>42.8 of 42 seconds | 63&nbsp;% |
| [Casio Loopy](consoles/casio-loopy/version-1/)<br>version 1 | Gloopy<br>42.6 of 42.2 seconds | 63&nbsp;% |
| [Casio PV-1000](consoles/pv-1000/version-1/)<br>version 1 | MAME<br>43.1 of 42.5 seconds | 41&nbsp;% |
| [Channel F](consoles/channelf/version-1/)<br>version 1 | FreeChaF<br>42.2 of 42 seconds | 7&nbsp;% |
| [ColecoVision](consoles/colecovision/)<br>version 3 | not noted, with a start file<br>full speed, right check number, 60 pictures a second | 15&nbsp;% † |
| [CreatiVision](consoles/creativision/)<br>version 3 | JollyCV, with our fix and a speed repair ([its page](consoles/creativision/) says more)<br>right check number, no slowdown reported | 21&nbsp;% † |
| [Entex Adventure Vision](consoles/adventure-vision/)<br>version 1 | MAME<br>42.5 of 42 seconds | 60&nbsp;% |
| [GameCube](consoles/gamecube/)<br>version 2 | Dolphin, the one in the core pack with three options on<br>**too slow**: about 42 of 60 new pictures a second (a build a few fixes older), right check number. An earlier build of ours reached about 43&nbsp;% speed | not noted § |
| [GameTank](consoles/gametank/)<br>version 2 | GameTank<br>41.8 of 42 seconds | 28&nbsp;% |
| [Genesis](consoles/genesis/)<br>version 3 | PicoDrive<br>full speed, right check number, 60 pictures a second | not noted |
| [Intellivision](consoles/intellivision/)<br>version 3 | FreeIntv, with our own start program<br>full speed, right check number, 60 pictures a second | 12&nbsp;% † |
| [Interton VC 4000](consoles/vc4000/)<br>version 2 | MAME<br>full speed, right check number, 50 of 50 pictures a second. AmiArcadia set to Interton and PAL too (load 32&nbsp;%) | 35&nbsp;% § |
| [LJN VideoArt](consoles/videoart/)<br>version 1 | MAME<br>42.8 of 42 seconds. It starts only two times in three | 100&nbsp;% |
| [Master System](consoles/sms/)<br>version 3 | PicoDrive<br>full speed, right check number, 60 pictures a second | not noted |
| [My Vision](consoles/my-vision/)<br>version 1 | JollyCV<br>43.2 of 42.2 seconds | 22&nbsp;% |
| [Neo Geo AES](consoles/neo-geo/version-1/)<br>version 1 | Geolith, with our own start files<br>42.6 of 42.3 seconds | 77&nbsp;% |
| [NES](consoles/nes/)<br>version 5 | FCEUmm<br>full speed, right check number, 60 pictures a second | not noted |
| [Odyssey 2](consoles/odyssey2/)<br>version 3 | O2EM, with our own start program<br>right check number, no slowdown reported | 13&nbsp;% † |
| [Playdia](consoles/playdia/version-1/)<br>version 1 | PlaydiaEmu<br>about 42 of 42 seconds | 12&nbsp;% |
| [PlayStation](consoles/ps1/)<br>version 6 | PCSX ReARMed<br>full speed, right check number, 60 pictures a second | 20&nbsp;% |
| [RCA Studio II](consoles/studio2/version-1/)<br>version 1 | MAME<br>42.8 of 42.4 seconds | 37&nbsp;% |
| [Sega CD](consoles/sega-cd/)<br>version 1 | PicoDrive<br>42.9 of 42.1 seconds | 38&nbsp;% |
| [Sega Pico](consoles/sega-pico/version-1/)<br>version 1 | PicoDrive<br>42.2 of 42 seconds | 31&nbsp;% |
| [SG-1000](consoles/sg1000/)<br>version 3 | PicoDrive, with "Master System ROM Mapping" set to "Sega"<br>full speed, right check number, 59.5 pictures a second | 7&nbsp;% § |
| [SNES](consoles/snes/)<br>version 4 | Snes9x, not our sped-up one<br>full speed, right check number, 60 pictures a second | not noted |
| [SNES](consoles/snes/)<br>version 2 | Snes9x<br>42.4 of 42 seconds | 72&nbsp;% |
| [Super A'can](consoles/super-acan/version-1/)<br>version 1 | Funacan<br>42.2 of 42.2 seconds | average 47&nbsp;% |
| [Super Cassette Vision](consoles/super-cassette-vision/)<br>version 2 | EmuSCV<br>full speed, right check number, 59.5 pictures a second | 15&nbsp;% § |
| [Super Game Boy](consoles/sgb/)<br>version 2 | mGBA, the build that comes with NextUI<br>full speed, right check number, 59.5 pictures a second | not noted |
| [SuperGrafx](consoles/supergrafx/)<br>version 3 | Beetle SuperGrafx<br>full speed, right check number, 60 pictures a second | 22&nbsp;% † |
| [TurboGrafx-16](consoles/turbografx-16/)<br>version 3 | Beetle PCE Fast<br>full speed, right check number, 60 pictures a second | 17&nbsp;% † |
| [TurboGrafx-CD](consoles/turbografx-cd/)<br>version 2 | Beetle PCE Fast<br>full speed, right check number, 60 pictures a second | 19&nbsp;% † |
| [TV Boy](consoles/tv-boy/)<br>version 1 | MAME<br>42.2 of 42 seconds | 86&nbsp;% |
| [Vectrex](consoles/vectrex/version-2/)<br>version 2 | VecX<br>time not noted, full speed is 42 | 19&nbsp;% |
| [VideoBrain](consoles/videobrain/)<br>version 1 | MAME<br>43.0 of 42.6 seconds | 55&nbsp;% |
| [Videopac+ G7400](consoles/videopac-plus/version-1/)<br>version 1 | O2EM, with our own start program<br>42.3 of 42 seconds | 19&nbsp;% |
| [VTech Socrates](consoles/socrates/version-1/)<br>version 1 | MAME<br>**too slow, 94&nbsp;% speed**: 44.6 of 42 seconds | 41&nbsp;% |

### Handhelds and calculators

| Game | Core and result | Load |
|---|---|---|
| [Atari Lynx](handhelds/atari-lynx/version-2/)<br>version 2 | Handy<br>42.4 of 42.2 seconds | 26&nbsp;% |
| [Bit Corporation Gamate](handhelds/gamate/version-1/)<br>version 1 | MAME<br>43.1 of 42.2 seconds | 52&nbsp;% |
| [Casio CFX-9850](handhelds/casio-cfx9850/)<br>version 1 | MAME<br>**too slow, 96&nbsp;% speed**: 43.8 of 42 seconds | 24&nbsp;% |
| [Dreamcast VMU](handhelds/dreamcast-vmu/version-2/)<br>version 2 | VeMUlator<br>45.9 of 45.4 seconds | 7&nbsp;% |
| [Game & Watch (gw-libretro)](handhelds/game-and-watch/version-2/)<br>version 2 | gw-libretro<br>42.2 of 42 seconds | 52&nbsp;% |
| [Game Boy](handhelds/gb/)<br>version 3 | Gambatte<br>full speed, right check number, 59.7 pictures a second | 15&nbsp;% |
| [Game Boy Advance](handhelds/gba/)<br>version 4 | mGBA, the build that comes with NextUI<br>full speed, right check number, 60 pictures a second | 82&nbsp;% |
| [Game Boy Advance](handhelds/gba/)<br>version 2 | most likely mGBA (not noted)<br>42.6 of 42.2 seconds | 64&nbsp;% |
| [Game Boy Color](handhelds/gbc/)<br>version 2 | Gambatte<br>full speed, right check number, 59.7 pictures a second | 28&nbsp;% |
| [Game Gear](handhelds/gg/)<br>version 3 | PicoDrive<br>full speed, right check number, 60 pictures a second | not noted |
| [Game.com](handhelds/game-com/version-2/)<br>version 2 | Cub Spiele.Com, with our own start file<br>42.8 of 42 seconds | 59&nbsp;% |
| [HP 48](handhelds/hp48/)<br>version 1 | MAME<br>**too slow, 93&nbsp;% speed**: 45.3 of 42 seconds | 23&nbsp;% |
| [Mega Duck](handhelds/mega-duck/version-1/)<br>version 1 | SameDuck<br>42.5 of 42.2 seconds | 60&nbsp;% |
| [Milton Bradley Microvision](handhelds/microvision/version-1/)<br>version 1 | MAME<br>right result page, the time wasn't measured. It starts only one time in two | not measured |
| [Neo Geo Pocket](handhelds/neo-geo-pocket/version-2/)<br>version 2 | RACE<br>42.5 of 42.2 seconds | 27&nbsp;% |
| [Neo Geo Pocket Color](handhelds/neo-geo-pocket-color/version-2/)<br>version 2 | RACE<br>42.4 of 42.2 seconds | 27&nbsp;% |
| [Nintendo DS](handhelds/nds/)<br>version 3 | DraStic, which isn't free<br>full speed: 60 pictures a second, 42.0 seconds | 82&nbsp;% |
| [Palm](handhelds/palm/)<br>version 2 | Mu, with our own start file<br>42.3 of 42 seconds | 20&nbsp;% |
| [PocketStation](handhelds/pocketstation/version-2/)<br>version 2 | Pokket, with our own start file<br>42.2 of 42 seconds | 34&nbsp;% |
| [Pokemon mini](handhelds/pokemon-mini/version-2/)<br>version 2 | PokeMini<br>42.3 of 42 seconds | 22&nbsp;% |
| [Sharp PC-1500](handhelds/sharp-pc1500/)<br>version 1 | MAME<br>right result page, the time wasn't measured. It starts only two times in three | 10&nbsp;% |
| [Supervision](handhelds/supervision/version-2/)<br>version 2 | Potator<br>42.8 of 42.2 seconds | 11&nbsp;% |
| [Tamagotchi (1996)](handhelds/tamagotchi/version-1/)<br>version 1 | TamaLIBretro<br>right result page, the time wasn't clear | 4&nbsp;% |
| [TI-83 Plus](handhelds/ti-83-plus/)<br>version 1 | MAME<br>42.3 of 42 seconds | 32&nbsp;% |
| [TI-85](handhelds/ti-85/)<br>version 1 | MAME<br>42.1 of 42 seconds | 21&nbsp;% |
| [TI-89](handhelds/ti-89/)<br>version 1 | MAME<br>42.2 of 42 seconds | 44&nbsp;% |
| [TimeTop GameKing](handhelds/gameking/version-1/)<br>version 1 | MAME<br>42.0 of 42 seconds | 61&nbsp;% |
| [Virtual Boy](handhelds/virtual-boy/version-2/)<br>version 2 | Beetle VB<br>41.8 of 41.8 seconds | 49&nbsp;% |
| [WonderSwan](handhelds/wonderswan/version-2/)<br>version 2 | Beetle WonderSwan<br>42.1 of 41.7 seconds | 40&nbsp;% |
| [WonderSwan Color](handhelds/wonderswan-color/version-2/)<br>version 2 | Beetle WonderSwan<br>42.6 of 41.7 seconds | 42&nbsp;% |

### Home computers

| Game | Core and result | Load |
|---|---|---|
| [Altair 8800](computers/altair/)<br>version 1 | MAME<br>**too slow, about 90&nbsp;% speed**: 45 to 48 of 42 seconds | 99&nbsp;% |
| [Amiga](computers/amiga/)<br>version 2 | PUAE 2021<br>42.9 of 42 seconds | 49&nbsp;% |
| [Amstrad CPC](computers/cpc/)<br>version 2 | Caprice32<br>42.3 of 42 seconds | 45&nbsp;% |
| [Apple I](computers/apple1/)<br>version 1 | MAME<br>**too slow, about 88&nbsp;% speed**: 47.9 of 42 seconds. The watch may have been running on the title and result pages too | 62&nbsp;% |
| [Apple III](computers/apple3/)<br>version 1 | MAME<br>**too slow, 93&nbsp;% speed**: 45.0 of 42 seconds | 99&nbsp;% |
| [Apple Macintosh](computers/macintosh/)<br>version 2 | Mini vMac, with our own start file<br>42.8 of 42 seconds | 33&nbsp;% |
| [Atari 800 / XL / XE](computers/atari800/)<br>version 3 | Atari800<br>right check number, no slowdown reported | 12&nbsp;% † |
| [Atari ST](computers/atarist/)<br>version 2 | hatariB, with the free EmuTOS<br>43.4 of 42 seconds. It needs "Core Sync" on Native in NextUI's player, else it runs too fast | 57&nbsp;% |
| [Bandai RX-78](computers/rx78/)<br>version 1 | MAME<br>43.5 of 42 seconds | average 98&nbsp;% |
| [Camputers Lynx](computers/camplynx/)<br>version 1 | MAME<br>42.9 of 42 seconds. An earlier run took 71.6 | average 93&nbsp;% |
| [Central Data 2650 (Signetics 2650)](computers/cd2650/)<br>version 1 | MAME<br>right result page, time not measured | average 66&nbsp;% |
| [Commodore 64](computers/c64-c128/)<br>version 2 | VICE x64<br>42.2 of 42 seconds | 37&nbsp;% |
| [Commodore PET](computers/pet/)<br>version 2 | VICE xpet<br>42.3 of 42 seconds | 34&nbsp;% |
| [Commodore Plus/4](computers/plus4/)<br>version 2 | VICE xplus4<br>43.2 of 42 seconds | 34&nbsp;% |
| [Commodore VIC-20](computers/vic20/)<br>version 2 | VICE xvic<br>42.2 of 42 seconds | 37&nbsp;% |
| [Compucolor II](computers/ccii/)<br>version 1 | MAME<br>42.8 of 42 seconds | average 59&nbsp;% |
| [DAI Personal Computer](computers/dai/)<br>version 1 | MAME<br>**too slow, 72&nbsp;% speed**: 58.1 of 42 seconds | average 100&nbsp;% |
| [DOS (PC)](computers/dos/)<br>version 2 | DOSBox Pure<br>**too slow, 84&nbsp;% speed**: 49.9 of 42 seconds | 29&nbsp;% |
| [Dragon 64](computers/dragon/)<br>version 1 | MAME<br>42.5 of 42 seconds | 38&nbsp;% |
| [EACA Colour Genie](computers/genie/)<br>version 1 | MAME<br>42.2 of 42 seconds | average 50&nbsp;% |
| [Elektronika BK-0010](computers/bk0010/)<br>version 2 | bk, with our own start files<br>43 to 44 of 43.5 seconds | 12&nbsp;% |
| [Exelvision EXL 100](computers/exl/)<br>version 1 | MAME<br>42.2 of 42 seconds | average 78&nbsp;% |
| [Exidy Sorcerer](computers/sorcerer/)<br>version 1 | MAME<br>42.8 of 42 seconds | average 83&nbsp;% |
| [Galaksija](computers/galaksija/)<br>version 2 | Galaksija<br>41.9 of 42 seconds | 15&nbsp;% |
| [Grundy NewBrain](computers/newbrain/)<br>version 1 | MAME<br>**too slow, about 90&nbsp;% speed**: 45 to 48 of 42 seconds | average 99&nbsp;% |
| [Hector 2HR, 2HR+, HRX](computers/hector/)<br>version 1 | MAME<br>42.0 of 42 seconds | average 33&nbsp;% |
| [Hitachi Basic Master Jr.](computers/bmjr/)<br>version 1 | MAME<br>43.0 of 42 seconds | average 31&nbsp;% |
| [HP-85](computers/hp85/)<br>version 1 | MAME<br>43.0 of 42 seconds | average 40&nbsp;% |
| [Interact Family Computer, Hector 1](computers/interact/)<br>version 1 | MAME<br>43.4 of 42 seconds | average 16&nbsp;% |
| [Jupiter Ace](computers/jupace/)<br>version 1 | MAME<br>40.9 of 42 seconds | average 67&nbsp;% |
| [Kaypro II](computers/kaypro/)<br>version 1 | MAME<br>right result page, time not measured | average 94&nbsp;% |
| [Luxor ABC 80](computers/abc80/)<br>version 1 | MAME<br>42.2 of 42 seconds | average 75&nbsp;% |
| [Matra Alice 32, Alice 90](computers/alice90/)<br>version 1 | MAME<br>43.3 of 42.5 seconds | average 66&nbsp;% |
| [Mattel Aquarius](computers/aquarius/)<br>version 1 | MAME<br>42.4 of 42 seconds | 80&nbsp;% |
| [Memotech MTX](computers/mtx/)<br>version 1 | MAME<br>42.6 of 42 seconds | 79&nbsp;% |
| [Meritum I](computers/meritum/)<br>version 1 | MAME<br>42.1 of 42 seconds | average 37&nbsp;% |
| [Microbee](computers/mbee/)<br>version 1 | MAME<br>42.3 of 42 seconds | average 68&nbsp;% |
| [Mitsubishi Multi 8](computers/multi8/)<br>version 1 | MAME<br>41.4 of 42 seconds | average 99&nbsp;% |
| [MSX](computers/msx/)<br>version 2 | blueMSX, with C-BIOS<br>42.9 of 42 seconds | 24&nbsp;% |
| [Nascom 2](computers/nascom/)<br>version 1 | MAME<br>42.1 of 42 seconds | average 44&nbsp;% |
| [National JR-100](computers/jr100/)<br>version 1 | MAME<br>43.3 of 42 seconds | average 66&nbsp;% |
| [NEC PC-6001](computers/pc6001/)<br>version 1 | MAME<br>65.6 of 64.6 seconds | average 60&nbsp;% |
| [NEC PC-88](computers/pc88/)<br>version 2 | QUASI88, with our own start files<br>42.5 of 42 seconds | 14&nbsp;% |
| [NEC PC-98](computers/pc98/)<br>version 2 | Neko Project II kai<br>42.5 of 42 seconds | 32&nbsp;% |
| [NEC TK-80](computers/tk80/)<br>version 1 | MAME<br>42.5 of 42 seconds | average 15&nbsp;% |
| [Ohio Scientific Challenger 1P](computers/osi/)<br>version 1 | MAME<br>43.3 of 42 seconds | average 90&nbsp;% |
| [Oric](computers/oric/)<br>version 1 | MAME<br>42.1 of 42 seconds | 34&nbsp;% |
| [Osborne 1](computers/osborne/)<br>version 1 | MAME<br>**too slow, 82&nbsp;% speed**: 51.5 of 42 seconds | average 99&nbsp;% |
| [PEL Orao](computers/orao/)<br>version 1 | MAME<br>**too slow, 95&nbsp;% speed**: 44.8 of 42.5 seconds | average 35&nbsp;% |
| [Philips VG 5000](computers/vg5000/)<br>version 1 | MAME<br>42.1 of 42 seconds | average 61&nbsp;% |
| [PMD 85](computers/pmd85/)<br>version 1 | MAME<br>42.1 of 42 seconds | average 38&nbsp;% |
| [PolyMorphic Poly-88](computers/poly88/)<br>version 1 | MAME, repaired<br>**too slow, 92&nbsp;% speed**: 43.0 of 39.4 seconds | average 99&nbsp;% |
| [RCA COSMAC VIP](computers/vip/)<br>version 1 | MAME<br>42.5 of 42 seconds | average 35&nbsp;% |
| [Research Machines 380Z](computers/rm380z/)<br>version 1 | MAME<br>42.7 of 42 seconds | average 78&nbsp;% |
| [SAM Coupé](computers/sam/)<br>version 1 | MAME<br>**too slow, 52&nbsp;% speed**: 81.1 of 42 seconds | average 99&nbsp;% |
| [Samsung SPC-1000](computers/spc1000/)<br>version 1 | MAME<br>**too slow, 95&nbsp;% speed**: 45.2 of 43.1 seconds | average 31&nbsp;% |
| [Science of Cambridge MK14](computers/mk14/)<br>version 1 | MAME<br>about 42 of 42 seconds | average 36&nbsp;% |
| [Sharp MZ-2000, MZ-2200, MZ-80B](computers/mz2000/)<br>version 1 | MAME<br>**too slow, 88&nbsp;% speed**: 47.5 of 42 seconds | 99&nbsp;% |
| [Sharp MZ-700](computers/mz700/)<br>version 1 | MAME<br>42.0 of 42 seconds | 39&nbsp;% |
| [Sharp MZ-80K](computers/mz80k/)<br>version 1 | MAME<br>42.6 of 42 seconds | 38&nbsp;% |
| [Sharp X1](computers/x1/)<br>version 2 | X Millennium<br>about 97&nbsp;% speed: 45.1 of 43.6 seconds | 8&nbsp;% |
| [Sharp X68000](computers/x68000/)<br>version 2 | PX68k, with our own start file<br>**too fast**: 39.5 of 42 seconds | 29&nbsp;% |
| [Sinclair QL](computers/ql/)<br>version 1 | MAME<br>**too slow, about 89&nbsp;% speed**: 45 to 49 of 42 seconds | 99&nbsp;% |
| [Sinclair ZX80](computers/zx80/)<br>version 1 | MAME<br>42.6 of 42 seconds | 74&nbsp;% |
| [Sol-20](computers/sol20/)<br>version 1 | MAME<br>**too fast**: 40.5 of 42 seconds | average 73&nbsp;% |
| [Sord M5](computers/m5/)<br>version 1 | MAME<br>42.8 of 42 seconds | 72&nbsp;% |
| [Spectravideo SV-318/328](computers/sv328/)<br>version 1 | MAME<br>42.8 of 42 seconds | 71&nbsp;% |
| [SWTPC 6800](computers/swtpc/)<br>version 1 | MAME<br>about 42 of 42 seconds | average 98&nbsp;% |
| [Tandy Color Computer](computers/coco/)<br>version 1 | MAME<br>43.8 of 42.8 seconds | 47&nbsp;% |
| [Tangerine Microtan 65](computers/microtan/)<br>version 1 | MAME, repaired<br>42.4 of 42 seconds | average 59&nbsp;% |
| [Tatung Einstein](computers/einstein/)<br>version 1 | MAME<br>42.2 of 42 seconds | 65&nbsp;% |
| [Thomson MO5](computers/thomson/)<br>version 2 | Theodore<br>43.3 of 42 seconds | 14&nbsp;% |
| [Timex Sinclair 2068](computers/ts2068/)<br>version 1 | MAME<br>**too slow, 79&nbsp;% speed**: 53.2 of 42 seconds | 99&nbsp;% |
| [Tomy Tutor](computers/tutor/)<br>version 1 | MAME<br>**too slow, 79&nbsp;% speed**: 53.0 of 42 seconds | average 99&nbsp;% |
| [Toshiba Pasopia](computers/pasopia/)<br>version 1 | MAME<br>43.4 of 42 seconds | average 46&nbsp;% |
| [Transam Triton](computers/triton/)<br>version 1 | MAME<br>42.2 of 42 seconds | average 65&nbsp;% |
| [TRS-80](computers/trs80/)<br>version 1 | MAME<br>42.7 of 42 seconds | 50&nbsp;% |
| [TRS-80 MC-10, Matra Alice](computers/mc10/)<br>version 1 | MAME<br>**too slow, 94&nbsp;% speed**: 45.0 of 42.5 seconds | 28&nbsp;% |
| [Videoton TVC](computers/tvc/)<br>version 1 | MAME<br>44.0 of 43.8 seconds | average 62&nbsp;% |
| [VTech Laser 200/310, VZ200/300](computers/vz/)<br>version 1 | MAME<br>**too slow, 87&nbsp;% speed**: 48.2 of 42 seconds | 49&nbsp;% |
| [ZX Spectrum](computers/spectrum/)<br>version 2 | Fuse<br>42.0 of 42 seconds | 9&nbsp;% |
| [ZX81](computers/zx81/)<br>version 2 | EightyOne<br>41.0 of 42 seconds | 34&nbsp;% |

### Arcade

| Game | Core and result | Load |
|---|---|---|
| [Arcade](arcade/arcade/version-3/)<br>version 3 | FBNeo<br>full speed, right check number, 60 pictures a second | 35&nbsp;% † |
| [Atomiswave](arcade/atomiswave/)<br>version 3 | Flycast (update 7), with our own start file<br>full speed, right check number, 59.7 to 60 pictures a second | not noted |
| [Naomi](arcade/naomi/)<br>version 3 | Flycast (update 7), with our own start file<br>full speed, right check number, 59.7 to 60 pictures a second | not noted |

### Game engines

| Game | Core and result | Load |
|---|---|---|
| [CHIP-8 (XO-CHIP)](engines/chip8/)<br>version 1 | JAXE<br>42.2 of 42 seconds | average 2&nbsp;% |
| [Flashback engine](engines/flashback/)<br>version 2 | REminiscence<br>about 42 of 42 seconds | average 6&nbsp;% |
| [LowRes NX](engines/lowresnx/)<br>version 2 | LowRes NX<br>42.6 of 42 seconds | average 21&nbsp;% |
| [PICO-8, without FLIGHT](engines/pico8/)<br>version 1 | FAKE-08<br>31.2 of 31.5 seconds | 36&nbsp;% |
| [ScummVM](engines/scummvm/)<br>version 2 | ScummVM<br>42.3 of 42 seconds | average 30&nbsp;% |
| [Wolfenstein 3D engine](engines/wolf3d/)<br>version 2 | ECWolf<br>42.2 of 42 seconds. It needs "Core Sync" on Native in NextUI's player | average 63&nbsp;% |

### Tried, but it doesn't work

These aren't counted as run.

- **Naomi 2, version 1** in Flycast: far too slow, the first scene alone took 86 seconds. Version 3 has not been tried.
- **Epoch Game Pocket Computer** and **KIM-1** in MAME: with a repaired MAME they now start, but a whole run hasn't been made.

## Original cores, to compare

| Game | Core and result | Load |
|---|---|---|
| [Dreamcast](consoles/dreamcast/)<br>version 3 | Flycast, original<br>score 806 of 1000, 47.5 to 49.5 pictures a second, right check number. Ours: 993 | not noted ‡ |
| [Game Boy Advance](handhelds/gba/)<br>version 4 | mGBA, original (0756cfb, the libretro build)<br>full speed, right check number, 60 pictures a second | 61&nbsp;% † |
| [Game Boy Advance](handhelds/gba/)<br>version 4 | mGBA, the build that comes with NextUI (32de792)<br>full speed, right check number, 60 pictures a second | 77&nbsp;% † |
| [Game Boy Advance](handhelds/gba/)<br>version 4 | gpSP, the build that comes with NextUI<br>full speed, right check number, 60 pictures a second | 12&nbsp;% † |
| [Super Nintendo](consoles/snes/)<br>version 4 | Snes9x, original<br>full speed, 60 pictures a second, right check number | not noted † |
| [Super Nintendo](consoles/snes/)<br>version 4 | Snes9x, the build that comes with NextUI<br>full speed, right check number, 60 pictures a second | 56&nbsp;% † |
| [PSP](handhelds/psp/)<br>version 4 | PPSSPP, original<br>score 880 of 1000, right check number. Ours: 978 | not noted ‡ |
| [Nintendo 64](consoles/n64/)<br>version 5 | Mupen64Plus-Next, original<br>score 272 of 1000, right check number. Ours: 695 | not noted § |
| [Sega Saturn](consoles/saturn/)<br>version 2 | YabaSanshiro, original<br>about 150 seconds, full speed is 42 (28&nbsp;% speed). Ours: about 126 | 99&nbsp;% and 96&nbsp;% † |
| [PSP](handhelds/psp/)<br>version 1 | PPSSPP, original<br>score 995, 59.2 to 60 of 60 pictures a second | 57 to 72&nbsp;% of one, 36 to 46&nbsp;% of another |
| [PSP](handhelds/psp/)<br>version 2 | PPSSPP, before our work, with our own player<br>score 755: 30.0, 51.0, 53.8 and 51.0 of 60 pictures a second | up to 100&nbsp;% |
| [Nintendo 64](consoles/n64/)<br>version 1 | Mupen64Plus-Next, original<br>score 639, 18 to 20 of 30 pictures a second | 41 to 53&nbsp;% |
| [Nintendo 64](consoles/n64/)<br>version 3 | Mupen64Plus-Next, before our work, with our own player<br>score 442: WORLD 46, CROWD 50, EFFECTS 42, SPLIT 39&nbsp;% | not measured |
| [SNES](consoles/snes/)<br>version 2 | Snes9x, usual core, a second run<br>98&nbsp;% speed: 42.7 seconds instead of 42 | up to 70&nbsp;%, 53&nbsp;% on average |
| [Game Boy Advance](handhelds/gba/)<br>version 2 | mGBA, usual core, a second run<br>full speed: 42.2 seconds, as it should be | up to 59&nbsp;%, 47&nbsp;% on average |
| [Dreamcast](consoles/dreamcast/)<br>version 2 | Flycast, original, with our own player<br>score 738: 66, 68, 84 and 78&nbsp;% speed, 19.8 to 25.2 of 30 pictures a second | up to 77&nbsp;% |
| [Doom engine](engines/doom/)<br>version 2 | PrBoom, usual core<br>65&nbsp;% speed: 70.2 seconds instead of 45.3 | not measured |
| [PICO-8](engines/pico8/)<br>version 2 | FAKE-08, usual core<br>76&nbsp;% speed: 55.1 seconds instead of 42 | up to 57&nbsp;% |
| [Commodore 128](computers/c64-c128/)<br>version 1 | VICE, original<br>full speed, but "Restart" breaks the game | at most 92&nbsp;% |

## About these runs

Every check number that was read was right. The one of the Videopac+ wasn't read, and the Playdia game has none. The Quake II and Doom games show none, but the counts that the Doom game shows were right. **Nobody listened to the sound in these runs.** The games that aren't on this page haven't been run on the handheld.
