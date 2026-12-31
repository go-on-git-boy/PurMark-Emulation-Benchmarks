# APF MP1000 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download APF MP1000 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/apf-mp1000/APF%20MP1000%20Benchmark.zip)** (16 KB, a cartridge for the APF MP1000 and M1000 (1978), with our own start file)

Unpack the download, but not the zip in it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `apfm1000.zip`. Three bytes in it start our game. It's the same file as in version 1.

**Put it into MAME's rom folder only if you have no `apfm1000.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED 42 SECONDS | **Speed in per cent = 4200 / your measured seconds.** The game can't measure this itself. |
| PICTURES THAT CAME LATE | How many of the pictures weren't ready in time, in the console's own time. It should be 00. |
| The number of 8 digits | A number made from the pictures in the console's memory. **Version 2 has to show `F27A2D60`** and "AS IT SHOULD BE". Another number, with "NOT AS IT SHOULD", means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

The scenes are the ones of our [Dreamcast Benchmark](../dreamcast/): 64 by 32 big squares in 8 colors and black, 10 pictures a second. Every 2 by 2 squares share one color. The camera stands still, and the singing cat and the guitar were drawn again by hand. The cartridge has 14 KB, as much as the console's BASIC cartridge. The console has one voice of one loudness, so it plays the riff in short notes, with a short pause in each while it prepares the next picture.

The pictures above leave out a part of the dark border.

## Where it runs

```sh
mame apfm1000 -cart "APF MP1000 Benchmark.bin"
```

- Full runs in MAME 0.264 and 0.289 on a computer gave the right number, and every picture was as planned.
- Version 2 has not been run on a handheld or a real console yet.
- Version 1 ran on an Anbernic RG35XX SP with our own system, 43.5 seconds instead of 42, with at most 38 % of one processor core, in the core MAME. On slower handhelds MAME may be too heavy.

## Versions

- **2:** the new PurMark show, with music. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, start file, letters, scenes, cats, band and pictures were made for this game. No logo or program of the console's maker is in it, and the game isn't made or approved by APF.

- **Music:** a riff of "RIFFAGE" by go-on-git-boy, written as notes, under the same license.
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked in.
