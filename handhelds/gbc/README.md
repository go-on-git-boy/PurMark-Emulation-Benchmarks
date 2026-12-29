# Game Boy Color Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Game Boy Color Benchmark.gbc](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/gbc/Game%20Boy%20Color%20Benchmark.gbc)** (8 MB, for the Game Boy Color only)

It plays by itself, needs no button and stays on its result page. **Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game has no clock that shows the real time, so it can't know how long a run really took. At full speed it takes 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| 42.2 SECONDS = 100 % | **Speed in per cent = 4220 / your measured seconds.** |
| FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be 59.7 and 60 in every scene. Less means that the emulated console itself couldn't keep up. |
| SAME RUN | A number that shows whether every run is the same. **Version 2 has to show `8B5C3131`**, the same as SHOULD BE below it. Another number means that the emulator calculated something differently. |

**Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

## Where it runs

- **It runs only in emulators that start without the console's own start program (boot ROM).** That program looks for the maker's logo in the cartridge, and this file leaves the logo out on purpose, because it isn't ours. A real console refuses it for the same reason.
- Full runs on computers gave the right number and full picture rate in Gambatte (x86 and arm64), SameBoy, Gearboy, mGBA and VBA-M.
- **Version 2 ran on an Anbernic RG35XX SP** on 2026-12-25: full speed, with the right check number, 59.7 pictures a second.
- mGBA plays it much louder than the others, so turn it down there.
- **Sound repaired on 2026-12-29:** in mGBA, noise as loud as the music played along. Pictures, times and the check number stay the same, so it is still version 2. Since then it has run in Gambatte and mGBA (0.10.2 and commit 0756cfb) on a computer; the other runs above were made before.

<details>
<summary><b>Build</b></summary>

`bash ../gb/source/build.sh OUTFOLDER` on Ubuntu 24.04 with `gcc`, `python3`, `python3-numpy`, `python3-scipy` and `python3-pil`. It makes the Game Boy and the Game Boy Color file, exactly the ones for download. Another compiler or kind of processor can round differently. Then the check number is another one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, scenes, cat, band, pictures and letters were made for this game. No logo or program of the console's maker was copied, and the game isn't made or approved by Nintendo.

- **Music:** "RIFFAGE" by go-on-git-boy (guitar recorded, drums programmed), under the same license.
- **Sounds in CROWD:** [Gastric Distress](https://opengameart.org/content/gastric-distress) by LFA, public domain (CC0).
- **Cars:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).
