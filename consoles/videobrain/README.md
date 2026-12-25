# VideoBrain Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download VideoBrain Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/videobrain/VideoBrain%20Benchmark.zip)** (6 KB, a cartridge for the VideoBrain Family Computer (1977), with our own start file)

Unpack it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `vidbrain.zip`. Three bytes in it start our game.

**Put it into MAME's rom folder only if you have no `vidbrain.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.6 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | Eight aircraft that bounce and explode, a row of hills, three strips of land that move at different speeds, a ship that shoots; the sky changes to the ground in the middle of every picture |
| RACE | A road with bends out of ten blocks with moving stripes, three other cars in two sizes, hills, sky and road split in the middle of the picture |
| CROWD | Twelve people who walk and jump on three floors |
| BATTLE | A maze seen from inside: twelve rays for each picture, each one a hardware object of its own, and a robot in three sizes that the walls hide |
| Sound | One voice through the console's 2-bit converter, which the processor itself switches while it waits for the next picture |

The picture chip has 16 objects of any size with one colour each, and the game uses all of them. The change from sky to ground is made by the program at the right line, so its edge moves by some lines. That belongs to the game.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | 4260 / your measured seconds. 42.6 seconds are full speed. |
| FPS | Pictures a second in the console's own time, **not the speed of the emulator**. Full speed shows 20, 15, 20 and 12. |
| The number of 8 digits | A number made from everything that moves. **Version 1 has to show `D25BE7A2`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.289 and 0.264 on a computer gave the right number. Start it with:

```sh
mame vidbrain -cart "VideoBrain Benchmark.bin"
```

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 43.0 seconds from the first scene to the result page, full speed is 42.6, with at most 55 % of one processor core, in the core MAME. It has not been run on a real console. On slower handhelds MAME may be too heavy. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`BOOT=vidbrain.zip bash source/build.sh "VideoBrain Benchmark.bin"` with python3 alone. The translator for the console's processor (F8) is our own. A second build from the source here gave exactly the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by VideoBrain.

No library is linked in.
