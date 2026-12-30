# SG-1000 Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download SG-1000 Benchmark.sg](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/sg1000/SG-1000%20Benchmark.sg)** (1 MB, for the Sega SG-1000)

**In PicoDrive, first set the core option "Master System ROM Mapping" to "Sega", then start the game again.** Without it you only see a page that says so. Set it back to "Auto" for other games. Genesis Plus GX and Gearsystem need no setting.

It plays by itself, needs no button and no BIOS, and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED: 42 SECONDS | **Speed in per cent = 4200 / your measured seconds.** |
| GAME FPS, LOWEST | Steps a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60. The sparks move at every step, the drawings change 10 times a second. |
| SAME RUN CHECK | **Version 3 has to show `79F81EA7`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on a computer gave the right number at full speed in PicoDrive 2.05 (with the setting above), Genesis Plus GX 1.7.4 and Gearsystem (commit 5df4bb3). Gearsystem plays it about 10 dB louder.
- On an Anbernic RG35XX SP (2026-12-29), PicoDrive with "Master System ROM Mapping" set to "Sega": right check number, full speed (59.5 pictures a second, none late), busiest processor core 7 %. Without the setting it shows the "needs a setting" page.
- Not run on a real console yet. The game is much bigger than the console's own cartridges and switches its parts the way Sega's later ones do.

## Versions

- **3:** the new PurMark show. Results of version 2 can't be compared.
- **2:** [the earlier game](version-2/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cats, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Sega.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** pitch and loudness taken from [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

One part by others is linked into it: the small helper routines of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
