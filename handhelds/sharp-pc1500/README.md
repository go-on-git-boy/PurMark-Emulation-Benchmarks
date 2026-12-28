# Sharp PC-1500 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download pc1500.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/sharp-pc1500/pc1500.zip)** (5 KB, for the pocket computer Sharp PC-1500 of 1981, also sold as TRS-80 PC-2, in MAME)

**Don't unpack or rename the download.** Put it alone in a folder:

```sh
mame pc1500 -rompath FOLDER
```

**The file names belong to another thing.** MAME starts this computer only with files of these names, so the game takes the place of the computer's own program. Nothing of Sharp's is inside, and no system file is needed. MAME warns about wrong check sums and says that the machine isn't finished in it. **If you have a real file with this name, keep it, and don't put ours in its place.**

**For emulators only.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures a second in FLIGHT, RACE, CROWD and BATTLE. Full speed shows 16, 16, 16 and 08. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `C27C9768`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

Each scene always has the same steps with one picture each, and a slow device takes longer for a run.

## Where it runs

Full runs in MAME 0.264 and MAME 0.289 on computers gave the right number, at full speed.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, with at most 10 % of one processor core, in MAME. The time wasn't measured. **It started two times in three,** otherwise the screen stayed black.

It has not been run on a real PC-1500.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Sharp.

No library is linked in.
