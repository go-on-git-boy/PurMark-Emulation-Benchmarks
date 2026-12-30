# Super Cassette Vision Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Super Cassette Vision Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/super-cassette-vision/Super%20Cassette%20Vision%20Benchmark.zip)** (35 KB, for the Epoch Super Cassette Vision, with our own start file)

Unpack it. The console starts through a program of its own, which is copyrighted and not in this download. In its place we made `scv.zip`, which does nothing but start our game. It is the same as in version 1.

- **RetroArch, EmuSCV:** open the `.cart` file. Unpack `upd7801g.s01` from `scv.zip` into the system folder and set the core option "Check BIOS" to NO. If you have a real `upd7801g.s01`, keep it.
- **MAME:** `mame scv -cart "Super Cassette Vision Benchmark.bin"`, with `scv.zip` in the rom folder. MAME 0.264 plays the sound. Version 1 was silent in MAME 0.289 with our start file.

**Put it into MAME's rom folder only if you have no `scv.zip` there, and don't replace a real one with it.** MAME warns about wrong check sums and starts it all the same. It is untested with the real file.

It plays by itself, needs no button, and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED: 42 SECONDS | **Speed in per cent = 4200 / your measured seconds.** |
| GAME FPS, LOWEST | Steps a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 60. |
| SAME RUN CHECK | **Version 2 has to show `38E01A80`**, and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- Full runs on a computer gave the right number at full speed in EmuSCV 0.15 (commit 33900ce) and MAME 0.264. MAME plays it about 5 dB quieter.
- On an Anbernic RG35XX SP (2026-12-29), EmuSCV: right check number, full speed (59.5 pictures a second, none late), busiest processor core 15 %.
- Not run on a real console yet.

## Versions

- **2:** the new PurMark show. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cats, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Epoch.

- **Music:** a riff of "RIFFAGE" by go-on-git-boy, written as notes, under the same license.
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked in.
