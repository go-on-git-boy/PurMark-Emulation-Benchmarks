# LaserActive Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download LaserActive Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/laseractive/LaserActive%20Benchmark.zip)** (27 MB, for the Pioneer LaserActive (1993) with the NEC pack: a LaserDisc of our own and our own start file)

**It is for emulators only and can't run on a real LaserActive.** The console always starts with the program of its NEC pack. Our program takes its place, and our disc plays behind it.

Unpack it. Copy `pac-n10.bin` into the system folder of RetroArch, then open `LaserActive Benchmark.mmi` with the core Geargrafx. **If you have the console's own `pac-n10.bin`, keep a copy of it and put it back afterwards:** real discs need that one. The start file of version 1 doesn't work with this disc.

It plays by itself, needs no button, and stays on its result page.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| FULL SPEED: 42 SECONDS | **Speed in per cent = 4200 / your measured seconds.** |
| PICTURES, LOWEST | New pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should all be 60. |
| RUN CHECK | A number made from the rules of the scenes and from where the disc is after each quarter of a scene. **Version 2 has to show `7AB9E38C`** and "as it should be". Another number means that the emulator calculated something differently, or that the disc is out of step. |

**Compare only results of the same version.** It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

The scenes are a film on the disc, in 128 colors for each scene. Every picture of the disc holds two moments of the show, so 60 different pictures a second are possible. The console's screen is a little slower than the disc, so about every 8 seconds one of these moments is left out. The progress bar and the words of the result page come from the console itself, in front of the film. The song is the disc's own sound.

## Where it runs

- Full runs on a computer gave the right number at full speed, with every picture right, in the core Geargrafx (1.8.11) and in [our faster build of it](https://github.com/go-on-git-boy/h700-core-pack), built for the computer. We know of no other emulator that plays discs of the NEC pack.
- On that computer version 2 was no heavier than version 1.
- Version 2 has not been run on a handheld yet.

## Versions

- **2:** the new PurMark show, with the song. Results of version 1 can't be compared.
- **1:** [the earlier game](version-1/).

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, letters, film, scenes, cats, band and start file were made for this game. No logo or program of the makers is in it, and the game isn't made or approved by Pioneer or NEC.

- **Music:** "RIFFAGE" by go-on-git-boy, under the same license.
- **The microphone's voice in CROWD:** "Gastric Distress" by LFA, public domain (CC0).
- **Trucks in RACE:** drawn from the models of [Starter Kit Racing](https://github.com/KenneyNL/Starter-Kit-Racing) by Kenney, public domain (CC0).

No library is linked in.
