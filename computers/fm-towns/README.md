# FM Towns Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download FM Towns Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/fm-towns/FM%20Towns%20Benchmark.zip)** (2.1 MB, a disc with our own start files, for an FM Towns with 2 MB)

Unpack it. It starts by itself.

- **RetroArch, Geartowns:** copy the folder `geartowns` into RetroArch's system folder and open the `.cue`. The warning about unknown ROMs is right.
- **MAME:** put the same four files into `roms/fmtowns/` as `fmt_sys.rom`, `fmt_dos.rom`, `fmt_dic.rom` and `fmt_fnt.rom`, then `mame fmtowns -ramsize 6M -cdrm "FM Towns Benchmark.cue"`.

**If you have the real system files there, keep them and don't replace them with ours.** Ours are a small start program made by us (`FMT_SYS.ROM`) and three files full of zeros. They start only discs
that use the hardware alone, not ordinary games. With the real files our disc is untested.

It plays by itself, needs no button, and stays on its result page. A run takes **about 51 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 44 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Steps a second | What it loads |
|---|---|---|
| FLIGHT | 7.5 | mountains and lakes from a map of heights, drawn by the processor (54 steps far, 208 lines), 48 ships of up to 16 sprites |
| RACE | 20 | sky, hills and a bending road copied line by line by the processor, 18 cars and 64 trees, music from the disc |
| CROWD | 30 | 390 sprites, about all the sprite chip can draw in the time, over a garden of 512 by 256 points that glides both ways |
| BATTLE | 10 | a maze with textured walls drawn by the processor, 34 robots, explosions |

All scenes use 32,768 colours and both picture layers. Sound: 6 voices of the FM chip, 7 voices of the sample chip, and music from the disc in RACE. Each scene lasts 11 seconds at full speed and always has the same steps.

**The steps a second are what the oldest model (386, 16 MHz) can do. They don't mean that the emulator is slow.**

## The result page

| Name | Meaning |
|---|---|
| SCORE = 44000 / seconds | Divide 44000 by your measured seconds. 44 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the machine's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 7.5, 20 (19.8 is right too), 30 and 10. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `458D03FB`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of Geartowns (1.0.15) and in MAME 0.289. In Geartowns also as Model 1/2, UX, Marty, HR and MX.

It has not been run on a handheld or on a real FM Towns. An Anbernic RG35XX SP has no emulator for it so far. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUTFOLDER` on Ubuntu 24.04 with gcc 13, nasm, python3, numpy and Pillow. This gives exactly the files in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, start file, pictures, tables, music and letters were all made for this game. Nothing of Fujitsu's is in it, and it isn't made or approved by Fujitsu.

No library is linked in.
