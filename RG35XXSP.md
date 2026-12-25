# Results on the RG35XX SP

[Back to the main page](README.md)

Measured with these games on an Anbernic RG35XX SP (Allwinner H700 at 1512 MHz, our own system). "Sped-up core" means a core from our
[H700 core pack](https://github.com/go-on-git-boy/h700-core-pack), which also has the numbers of every scene. Compare only results of the same version.

## Sped-up cores, and the original cores beside them

| Game | Version | Core | Result | Load of one processor core |
|---|---|---|---|---|
| [Dreamcast](consoles/dreamcast/) | 2 | Flycast, sped-up (update 7) | score 989 of 1000, 29.2 to 30 of 30 pictures a second. 982 in a later run on battery | up to 88 % |
| [Dreamcast](consoles/dreamcast/) | 2 | Flycast, original, with our own player | score 738: 66, 68, 84 and 78 % speed, 19.8 to 25.2 of 30 pictures a second | up to 77 % |
| [Dreamcast](consoles/dreamcast/) | 1 | Flycast, sped-up | score 993 of 1000, 59.5 of 60 pictures a second | 41 % of one, 38 % of another |
| [Nintendo 64](consoles/n64/) | 1 | Mupen64Plus-Next, original | score 639, 18 to 20 of 30 pictures a second | 41 to 53 % |
| [Nintendo 64](consoles/n64/) | 2, same scenes as 1 | Mupen64Plus-Next, sped-up | score 993, 29.7 of 30 pictures a second | 52 to 75 % |
| [Nintendo 64](consoles/n64/) | 3 | Mupen64Plus-Next, sped-up (release 5) | score 994: WORLD 99, CROWD 99, EFFECTS 99, SPLIT 100 % | up to 81 % |
| [Nintendo 64](consoles/n64/) | 3 | Mupen64Plus-Next, sped-up (release 4) | score 977: WORLD 99, CROWD 99, EFFECTS 94, SPLIT 98 % | up to 82 % |
| [Nintendo 64](consoles/n64/) | 3 | Mupen64Plus-Next, sped-up (release 3) | score 929: WORLD 97, CROWD 99, EFFECTS 94, SPLIT 82 % | up to 99 % |
| [Nintendo 64](consoles/n64/) | 3 | Mupen64Plus-Next, sped-up (release 2) | score 830: WORLD 88, CROWD 95, EFFECTS 84, SPLIT 68 % | 90 to 98 % |
| [Nintendo 64](consoles/n64/) | 3 | Mupen64Plus-Next, before our work, with our own player | score 442: WORLD 46, CROWD 50, EFFECTS 42, SPLIT 39 % | not measured |
| [PSP](handhelds/psp/) | 1 | PPSSPP, original | score 995, 59.2 to 60 of 60 pictures a second | 57 to 72 % of one, 36 to 46 % of another |
| [PSP](handhelds/psp/) | 2 | PPSSPP, sped-up (release 3) | score 983: WORLD, CROWD and EFFECTS 99, LOGIC 98 % | up to 98 % |
| [PSP](handhelds/psp/) | 2 | PPSSPP, sped-up (release 2) | score 851: WORLD 58, CROWD and EFFECTS 99, LOGIC 94 % | 79 to 89 % |
| [PC-FX](consoles/pcfx/) | 2 | Beetle PC-FX, sped-up (release 2) | 98 % speed | up to 89 % |
| [PC-FX](consoles/pcfx/) | 2 | Beetle PC-FX, sped-up (release 1) | 97 to 99 % speed | 57 to 95 % |
| [Atari Jaguar](consoles/jaguar/) | 2 | Virtual Jaguar, sped-up (release 2) | 99 % speed | up to 89 % |
| [Atari Jaguar](consoles/jaguar/) | 2 | Virtual Jaguar, sped-up (release 1) | about 91 % speed: FLIGHT 80, RACE and CROWD 99, BATTLE 84 to 86 % | 68 to 99 % |
| [3DO](consoles/3do/) | 1 | Opera, sped-up | 99 % speed | up to 51 % |
| [SNES](consoles/snes/) | 2 | Snes9x, sped-up | full speed: 42.2 seconds instead of 42 | up to 64 %, 48 % on average |
| [SNES](consoles/snes/) | 2 | Snes9x, usual core, a second run | 98 % speed: 42.7 seconds instead of 42 | up to 70 %, 53 % on average |
| [Doom engine](engines/doom/) | 2 | PrBoom, usual core | 65 % speed: 70.2 seconds instead of 45.3 | not measured |
| [Doom engine](engines/doom/) | 2 | PrBoom, sped-up (release 2) | 94 % speed: 48.1 seconds instead of 45.3 | up to 89 % |
| [Doom engine](engines/doom/) | 2 | PrBoom, sped-up (release 1) | 94 % speed: 48.1 seconds instead of 45.3 | up to 99 % |
| [PICO-8](engines/pico8/) | 2 | FAKE-08, sped-up (release 2) | 99 % speed: 42.2 seconds instead of 42 | up to 46 % |
| [PICO-8](engines/pico8/) | 2 | FAKE-08, sped-up (release 1) | 98 % speed: 42.7 seconds instead of 42 | up to 47 % |
| [PICO-8](engines/pico8/) | 2 | FAKE-08, usual core | 76 % speed: 55.1 seconds instead of 42 | up to 57 % |
| [Quake engine](engines/quake/) | 1 | TyrQuake, sped-up (release 2) | about 98 % speed: 42.7 seconds instead of 42 | up to 99 % |
| [Quake engine](engines/quake/) | 1 | TyrQuake, sped-up (release 1) | about 98 % speed | up to 99 % |
| [Quake II engine](engines/quake2/) | 1 | vitaQuakeII, sped-up (release 3), 320 x 240 | about 95 % speed: 44.0 seconds instead of 42 | up to 83 % |
| [Quake II engine](engines/quake2/) | 1 | vitaQuakeII, sped-up (releases 1 and 2 alike), 320 x 240 | about 92 % speed, FLIGHT about 80 to 82 % | up to 100 % |
| [Arduboy](handhelds/arduboy/) | 1 | Arduous, sped-up | 99 % speed | at most 22 % |
| [Commander X16](computers/x16/) | 1 | x16emu, sped-up (release 2) | 98 % speed | up to 79 % |
| [Commander X16](computers/x16/) | 1 | x16emu, sped-up (release 1) | 97 to 100 % speed | 49 to 99 % |
| [Apple II](computers/apple2/) | 2 | AppleWin, sped-up | 98 % speed | at most 48 % |
| [Apple II](computers/apple2/) | 1 | AppleWin, sped-up | 99 % speed | 53 to 55 % |
| [BBC Micro](computers/bbc/) | 2 | b2, sped-up | 100 % speed | at most 56 % |
| [BBC Micro](computers/bbc/) | 1 | b2, sped-up | 100 % speed | 51 to 56 % |
| [CD-i](consoles/cdi/) | 1 | CDi 2015, sped-up | 98 % speed | up to 61 % |
| [Neo Geo CD](consoles/neo-geo-cd/) | 2 | NeoCD, sped-up | full speed: 42.4 seconds instead of 42.3 | up to 27 % |
| [Uzebox](consoles/uzebox/) | 1 | Uzem, sped-up | 98 % speed | up to 47 % |
| [MicroW8](engines/microw8/) | 2 | uw8, sped-up | 99 % speed | up to 74 % |
| [MicroW8](engines/microw8/) | 1 | uw8, sped-up | 99 % speed | up to 33 % |
| [Dingoo A320](handhelds/dingoo-a320/) | 2 | DingooEmu, sped-up | 99 % speed | up to 30 % |
| [P/ECE](handhelds/p-ece/) | 2 | piece-emu, sped-up | 99 % speed | up to 24 % |
| [Cassette Vision](consoles/cassette-vision/) | 1 | PD777, sped-up | 99 % speed | up to 21 % |
| [Commodore 128](computers/c64-c128/) | 2 | VICE x128, sped-up | 99 % speed | up to 53 % |
| [Commodore 128](computers/c64-c128/) | 1 | VICE x128, sped-up | full speed, "Restart" works | up to 53 % |
| [Commodore 128](computers/c64-c128/) | 1 | VICE, original | full speed, but "Restart" breaks the game | at most 92 % |

## 42 more games with the usual cores

All with a noted time ran at 97 to 100 % speed.

The time from the first scene to the result page, taken from pictures to about half a second. The screen shows 59.5 pictures a second instead of 60,
which makes most runs about 0.4 seconds longer. The time of the Vectrex wasn't noted, only its right result page.

| Game | Version | Core | Seconds | At full speed | Highest load of one processor core |
|---|---|---|---|---|---|
| [32X](consoles/32x/) | 1 | PicoDrive | 42.5 | 42.0 | 47 % |
| [Amiga](computers/amiga/) | 2 | PUAE 2021 | 42.9 | 42 | 49 % |
| [Amstrad CPC](computers/cpc/) | 2 | Caprice32 | 42.3 | 42 | 45 % |
| [Arcade](arcade/arcade/) | 1 | FBNeo | 42.8 | 42 | 51 % |
| [Atari 2600](consoles/atari2600/) | 2 | Stella 2014 | 42.4 | 42 | 22 % |
| [Atari 5200](consoles/atari5200/) | 2 | a5200 | 42.3 | 42 | 14 % |
| [Atari 7800](consoles/atari7800/) | 2 | ProSystem | 42.6 | 42 | 32 % |
| [Atari Lynx](handhelds/atari-lynx/) | 2 | Handy | 42.4 | 42.2 | 26 % |
| [ColecoVision](consoles/colecovision/) | 2 | not noted, with our own start program | 42.7 | 42 | 29 % |
| [Channel F](consoles/channelf/) | 1 | FreeChaF | 42.2 | 42 | 7 % |
| [Commodore 64](computers/c64-c128/) | 2 | VICE x64 | 42.2 | 42 | 37 % |
| [Commodore PET](computers/pet/) | 2 | VICE xpet | 42.3 | 42 | 34 % |
| [Commodore Plus/4](computers/plus4/) | 2 | VICE xplus4 | 43.2 | 42 | 34 % |
| [Commodore VIC-20](computers/vic20/) | 2 | VICE xvic | 42.2 | 42 | 37 % |
| [CreatiVision](consoles/creativision/) | 2 | JollyCV, with our fix and a speed repair ([its page](consoles/creativision/) says more) | 41.8 | 42 | 36 % |
| [Game Boy](handhelds/gb/) | 2 | Gambatte | 42.5 | 42.2 | 19 % |
| [Game Boy Advance](handhelds/gba/) | 2 | most likely mGBA (not noted) | 42.6 | 42.2 | 64 % |
| [Game Boy Color](handhelds/gbc/) | 1 | Gambatte | 42.6 | 42.2 | 29 % |
| [Game Gear](handhelds/gg/) | 2 | PicoDrive | 42.6 | 42.2 | 10 % |
| [Genesis](consoles/genesis/) | 2 | PicoDrive | 42.4 | 42 | 37 % |
| [Intellivision](consoles/intellivision/) | 2 | FreeIntv, with our own start program | 42.6 | 42 | 13 % |
| [Master System](consoles/sms/) | 2 | PicoDrive | 42.4 | 42.2 | 14 % |
| [MSX](computers/msx/) | 2 | blueMSX, with C-BIOS | 42.9 | 42 | 24 % |
| [Neo Geo AES](consoles/neo-geo/) | 1 | Geolith, with our own start files | 42.6 | 42.3 | 77 % |
| [Neo Geo Pocket](handhelds/neo-geo-pocket/) | 2 | RACE | 42.5 | 42.2 | 27 % |
| [Neo Geo Pocket Color](handhelds/neo-geo-pocket-color/) | 2 | RACE | 42.4 | 42.2 | 27 % |
| [NES](consoles/nes/) | 2 | FCEUmm | 42.6 | 41.9 | 22 % |
| [Odyssey 2](consoles/odyssey2/) | 2 | O2EM, with our own start program | 42.1 | 42 | 14 % |
| [PICO-8, without FLIGHT](engines/pico8/) | 1 | FAKE-08 | 31.2 | 31.5 | 36 % |
| [PlayStation](consoles/ps1/) | 3 | PCSX ReARMed | 42.6 | 42 | 37 % |
| [Pokemon mini](handhelds/pokemon-mini/) | 2 | PokeMini | 42.3 | 42 | 22 % |
| [Sega CD](consoles/sega-cd/) | 1 | PicoDrive | 42.9 | 42.1 | 38 % |
| [Sega Pico](consoles/sega-pico/) | 1 | PicoDrive | 42.2 | 42 | 31 % |
| [SG-1000](consoles/sg1000/) | 2 | PicoDrive | 42.6 | 42.2 | 13 % |
| [SNES](consoles/snes/) | 2 | Snes9x | 42.4 | 42 | 72 % |
| [Super Game Boy](consoles/sgb/) | 1 | mGBA | 44.0 | 42.8 | 30 % |
| [TurboGrafx-16](consoles/turbografx-16/) | 2 | Beetle PCE Fast | 42.2 | 42.2 | 26 % |
| [TurboGrafx-CD](consoles/turbografx-cd/) | 1 | Beetle PCE Fast | 42.7 | 42.2 | 41 % |
| [Vectrex](consoles/vectrex/) | 2 | VecX | not noted | 42 | 19 % |
| [Virtual Boy](handhelds/virtual-boy/) | 2 | Beetle VB | 41.8 | 41.8 | 49 % |
| [WonderSwan](handhelds/wonderswan/) | 2 | Beetle WonderSwan | 42.1 | 41.7 | 40 % |
| [WonderSwan Color](handhelds/wonderswan-color/) | 2 | Beetle WonderSwan | 42.6 | 41.7 | 42 % |

## About these runs

Every check number was right. The Quake II and Doom games show none, but the counts that the Doom game shows were right. **Nobody listened to the sound in these runs.** The other games haven't been run on the handheld yet.
