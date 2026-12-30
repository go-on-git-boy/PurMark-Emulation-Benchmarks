# Casio Loopy Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Casio Loopy Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/casio-loopy/Casio%20Loopy%20Benchmark.zip)** (7 MB, for the Casio Loopy)

Unpack it and start `Casio Loopy Benchmark.bin`. It plays by itself, needs no button, and stays on its result page.

- **RetroArch, core Gloopy 1.4.0 or newer (December 2026):** no other file is needed, for the music neither. The core has its own start program and its own instruments. An older Gloopy needs the console's start file, and plays no music without the console's sound file.
- **MAME:** start `Casio Loopy Benchmark (MAME).bin` from the folder `MAME`. It is the same game with the bytes in the order that MAME wants; the other file stays black there. MAME also wants the console's start file, which is copyrighted and not in this download. In its place we made `casloopy.zip`. It does nothing but start our game. **Put it into MAME's rom folder only if you have no `casloopy.zip` there, or ours of version 1, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED: 42 SECONDS | **Speed in per cent = 4200 / your measured seconds.** |
| PICTURES, LOWEST | New pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 30, 30, 30 and 20. |
| SAME RUN CHECK | A number made from the rules of the scenes and from everything that the console read for its pictures. **Version 2 has to show `EAF5DF5D`** and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

The pictures come from the cartridge, prepared, in 255 colors for each scene. The processor unpacks each one into the hidden picture while the last one shows. The drawing part of the program runs in the 1 KB of memory inside the processor.

## Where it runs

- Full runs on a computer gave the right number at full speed, with every picture right, in Gloopy 1.4.0 and 1.4.1 and in MAME 0.264.
- **Sound:** the music is notes for the console's own sound chip. The instruments come from the emulator, so it can sound a little different on a real console. Gloopy 1.4.0 and newer play it without extra files. MAME 0.264 has no sound for this console.
- Version 2 has not been run on a handheld or a real console yet.

Start it in MAME with `mame casloopy -cart "Casio Loopy Benchmark (MAME).bin"`.

## Versions

- **2:** the new PurMark show, with music. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, letters, scenes, cats, band and pictures were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Casio.

- **Music:** a riff of "RIFFAGE" by go-on-git-boy, written as notes, under the same license.
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

Parts by others that are linked into it: small arithmetic routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license).
