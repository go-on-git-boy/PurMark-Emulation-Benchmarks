# Socrates Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Socrates Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/socrates/Socrates%20Benchmark.zip)** (1.3 MB, for the VTech Socrates (1988), a cartridge and our own start file)

Unpack the download, but not the zip in it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `socrates.zip`, which does nothing but start our game.

**Put it into MAME's rom folder only if you have no `socrates.zip` there, or the one from version 1. Don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. The start file of version 1 doesn't work in newer versions of MAME, so take the new one. The cartridge should start with the real file too, which is untested.

It plays by itself, needs no button, and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED: 42 SECONDS | **Speed in per cent = 4200 / your measured seconds.** |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. It should be 9.9 and 9 in the first two scenes, 11.9 and 11 in the others. |
| SAME RUN CHECK | A number made from the pictures in the console's memory. **Version 2 has to show `7F94DC04`** and "AS IT SHOULD BE". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

The scenes are the ones of our [Dreamcast Benchmark](../dreamcast/), 240 by 200 points, with 16 colors in every line, 8 of them chosen for each pair of lines. The cartridge holds what changes from picture to picture. **The console has no dark reds, browns or purples**, so these are mixed from fine dots. The camera stands still in FLIGHT, CROWD and BATTLE, because it couldn't redraw everything in time. With 2 MB it's far bigger than a cartridge of its time.

## Where it runs

```sh
mame socrates -cart "Socrates Benchmark.bin"
```

- Full runs in MAME 0.264 and 0.289 on a computer gave the right number, and every picture was as planned.
- Version 2 has not been run on a handheld or a real console yet. MAME slows its processor down to come close to the real one, which is a guess, so a real console may run it a little differently.
- Version 1 ran on an Anbernic RG35XX SP with our own system, but too slow, at 94 % speed. MAME is too heavy for slower handhelds.

## Versions

- **2:** the new PurMark show, with music. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, start file, letters, scenes, cats, band and pictures were made for this game. No logo or program of the console's maker is in it, and the game isn't made or approved by VTech.

- **Music:** a riff of "RIFFAGE" by go-on-git-boy, written as notes, under the same license.
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

Parts by others that are linked into it:

- the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/))
