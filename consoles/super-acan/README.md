# Super A'can Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Super Acan Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/super-acan/Super%20Acan%20Benchmark.zip)** (3 MB, for the Funtech Super A'can, with our own start file)

Unpack it and start `Super Acan Benchmark.bin`. It plays by itself, needs no button, and stays on its result page.

The console starts through small files of its own, which are copyrighted and not in this download. In their place we made `supracan.zip`, the same as in version 1. It does nothing but start the cartridge.

- **RetroArch, core Funacan:** unpack `supracan.zip` into the folder `funacan` of RetroArch's system folder. The published Funacan refuses our start files. Our build of it, in the [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack), takes them.
- **MAME 0.289:** put `supracan.zip` into MAME's rom folder. MAME warns about wrong check sums and starts it all the same. MAME 0.264 shows only black.

**Use our start files only if you have no others there, and don't replace real ones with them.** It is untested with the real files.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED: 42 SECONDS | **Speed in per cent = 4200 / your measured seconds.** |
| PICTURES, LOWEST | New pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 20, 30, 20 and 15. |
| SAME RUN CHECK | A number made from the rules of the scenes and from everything that the console read for its pictures. **Version 2 has to show `036B69C5`** and "as it should be". Another number means that the emulator calculated something differently. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

The pictures come from the cartridge, prepared, in 255 colors for each scene. The processor unpacks each one into the hidden picture while the last one shows. The song is a recording. The processor hands it to the sound part 60 times a second.

## Where it runs

- Full runs on a computer gave the right number at full speed, with every picture right, in Funacan 1.0.3 (with our start files allowed) and in MAME 0.289.
- **Sound:** it plays in both. Version 1 was silent in Funacan, because only the console's sound processor can reach the sound chip there. Version 2 has a little program for that processor.
- MAME runs this console's processor a sixth slower than Funacan. The pictures are made so that they are in time in both.
- Version 2 has not been run on a handheld or a real console yet.

Start it in MAME with `mame supracan -cart "Super Acan Benchmark.bin"`.

## Versions

- **2:** the new PurMark show, with the song. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, letters, scenes, cats, band, pictures and start files were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Funtech.

- **Music:** "RIFFAGE" by go-on-git-boy, under the same license.
- **The microphone's voice in CROWD:** "Gastric Distress" by LFA, public domain (CC0).
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked in.
