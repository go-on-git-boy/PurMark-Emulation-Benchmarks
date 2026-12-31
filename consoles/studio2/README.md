# Studio II Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Studio II Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/studio2/Studio%20II%20Benchmark.zip)** (5 KB, a cartridge for the RCA Studio II (1977), with our own start file)

Unpack the download, but not the zip in it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `studio2.zip`. Thirteen bytes in it start our game. It's the same file as in version 1.

**Put it into MAME's rom folder only if you have no `studio2.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| 42 SECONDS | Full speed. **Speed in per cent = 4200 / your measured seconds.** The game can't measure this itself. |
| The number of 8 digits | A number made from the pictures in the console's memory. **Version 2 has to show `7A19258C`** and "RIGHT". Another number, with "WRONG", means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

The scenes are the ones of our [Dreamcast Benchmark](../dreamcast/), drawn anew for this console: 64 by 42 points in black and white. Program and pictures fit into the 2 KB of a cartridge of its time. That leaves room for one drawing of each scene and two or three steps of movement, 7.5 steps a second. The camera stands still. The console can only make one beep at one loudness, so it plays the rhythm of the riff in very short beeps.

The pictures above leave out a part of the black border.

## Where it runs

```sh
mame studio2 -cart "Studio II Benchmark.st2"
```

- Full runs in MAME 0.264 and 0.289 on a computer gave the right number, and every picture was as planned.
- Version 2 has not been run on a handheld or a real console yet.
- Version 1 ran on an Anbernic RG35XX SP with our own system at full speed, with at most 37 % of one processor core, in the core MAME. On slower handhelds MAME may be too heavy.

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, start file, letters, scenes, cats, band and pictures were made for this game. No logo or program of the console's maker is in it, and the game isn't made or approved by RCA.

- **Rhythm:** from a riff of "RIFFAGE" by go-on-git-boy, under the same license.

No library is linked in.
