# Saturn Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Saturn Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/saturn/Saturn%20Benchmark.zip)** (7.4 MB, a disc with our own start file, for a Sega Saturn)

The same show as the [Dreamcast version](../dreamcast/) of PurMark: its staging, figures, cameras and timing in 3D, at 60 pictures a second in all four scenes in the emulators named below (version 1: 30).

Unpack it and open the `.cue`.

- **Yabause** needs nothing else.
- **Beetle Saturn** wants a BIOS. Copy our `saturn-start.bin` into RetroArch's system folder twice, as `sega_101.bin` and as `mpr-17933.bin`.
- **Ymir** wants it as `saturn_bios.bin`, **Kronos** as `kronos/saturn_bios.bin`.

**If you already have files with these names, keep them, and don't put ours in their place.** Ours are made by us, with nothing of Sega's in them. It starts only discs of this simple kind, no bought games.

**A real BIOS and a real console won't start the disc,** because it doesn't have the maker's security code.

It plays by itself, needs no button, and stays on its result page.
**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes about 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens |
|---|---|
| FLIGHT | a cat falls upward out of its own mouth |
| RACE | every car is driven by a smaller car, on a tongue |
| CROWD | the microphone tells the jokes, the comedian is its stand |
| BATTLE | the band plays at its own funeral, cats hang on the strings |

There are no words in the scenes.

<details>
<summary><b>What differs from the Dreamcast version</b></summary>

- Fewer rows of loudspeakers in FLIGHT and of cats in front of the stage in BATTLE, and the far land ends a little earlier.
- Stage lights are drawn in layers, and mist as every second point.

</details>

## The result page

| Name | Meaning |
|---|---|
| YOUR SPEED | Divide the number shown there (about 4220) by your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60. |
| SAME RUN CHECK | A number made from everything that moves. **Version 2 has to show `DF0A76C1`.** Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

- Full runs on a computer gave the right number and 60 pictures a second in Beetle Saturn 1.32.1 and Ymir (x86).
- **Version 2 has not been run in Yabause, Kronos or on a real console.** **Version 2 ran on an Anbernic RG35XX SP** on 2026-12-27, in performance mode, in YabaSanshiro with our changes, and was too slow: about 126 seconds where full speed is 42 (timed from the progress bar; the check number was not read).
- By calculation, Beetle Saturn needs about twice one processor core of an Anbernic RG35XX SP, so it is not meant to be playable there. Version 1 ran on that handheld in YabaSanshiro with our changes and was too slow (67 % speed).
- Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh OUTPUT-FOLDER` on Ubuntu 24.04 with gcc-sh-elf, python3, numpy and Pillow gives exactly the disc above. `source/start-file/build.sh` makes the start file (needs gcc-sh-elf); it is the same as in version 1.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models and letters were made for our benchmark games. The music is "RIFFAGE" by go-on-git-boy, under the same license. The farts in it are from [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0). The start file was made for this game too. The disc begins with the words "SEGA SEGASATURN", because the console asks for them. It isn't made or approved by Sega.

Parts by others that are linked into it:

- helper routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
