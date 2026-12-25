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

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads | Pictures a second |
|---|---|---|
| FLIGHT | hills, 3 clouds, 8 saucers, shots and explosions, seen from the side | 16 |
| RACE | a road of two lanes seen from above, 7 cars that change lanes and our own | 16 |
| CROWD | 14 figures that run, jump and push each other, each compared with all others | 16 |
| BATTLE | a walk through a maze with walls up to 7 points high and 4 robots, 26 rays for each picture | 8 |

**The display is a single line of 156 by 7 points,** and the whole game takes place on it. Each scene always has the same steps with one picture each, and a slow device takes longer for a run. The game is silent, because MAME has no sound for this computer.

BATTLE needs nearly all of the emulated processor's time.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures a second in FLIGHT, RACE, CROWD and BATTLE. Full speed shows 16, 16, 16 and 08. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `C27C9768`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 and MAME 0.289 on computers gave the right number, at full speed.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number, with at most 10 % of one processor core, in MAME. The time wasn't measured. **It started two times in three,** otherwise the screen stayed black.

It has not been run on a real PC-1500.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh pc1500.zip` with python3. This gives exactly the file above. The assembler for the computer's processor is our own.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Sharp.

No library is linked in.
