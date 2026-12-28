# Gamate Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Gamate Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/gamate/Gamate%20Benchmark.zip)** (206 KB, for the Bit Corporation Gamate, with our own start file)

Unpack it. The console starts through a file of its own, which is copyrighted and not in this download. In its place we made `gamate.zip`. It says one word to the lock in the cartridge and starts our game, no other games. The word is the maker's name, because the lock asks for exactly that.

**Put it into MAME's rom folder only if you have no `gamate.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own time, so it can't know how long a run really took. At full speed it takes 42.3 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED % = 4230/SECONDS | **Speed in per cent = 4230 / your measured seconds.** A slow emulator makes your watch show more. |
| FPS, LOWEST | Pictures a second in the console's own time, and the lowest rate over fifteen pictures, **not the speed of the emulator**. They should be 13.9, 15.0, 20.0 and 9.3 (lowest 12, 14, 19, 9). Less means that the emulated console itself couldn't keep up. |
| CHECK | A number made from the pictures, read back from the display's memory. **Version 2 has to show `0A5DF682`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in lines of a picture that the check doesn't read at that moment.

The console has no room for a second picture in its memory, so a picture can be seen while it is being drawn.

## Where it runs

A full run on a computer in MAME 0.264 gave the right CHECK. Start it with:

```sh
mame gamate -cart "Gamate Benchmark.bin"
```

It has not been run on a handheld or on a real console.

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and tables were made for our games. No logo or program of the console's maker was copied, and the
game isn't made or approved by Bit Corporation.

Music: RIFFAGE by go-on-git-boy, played by the console's sound chip from its notes. The farts in CROWD are made by the same chip.

No library is linked in.
