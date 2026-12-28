# Roku Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Roku Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/roku/Roku%20Benchmark.zip)** (798 KB, for Roku's players and TV sets, and the emulator brs-engine)

**Don't unpack the download.** The zip is the whole app, and the emulator takes it as it is.

- **brs-engine**, for example its page BrightScript TV or its desktop program: open the zip as an app.
- **A real Roku** in developer mode should take the same zip on its web page for own apps. We haven't tried that.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second of **real time**, and the fewest in one second. 60 is the most. |
| TIME FOR THE SCENES | Real seconds for the four scenes, 42.0 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `414FF0F3`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

When the machine is late, pictures are left out, but no steps. At the latest every tenth step is drawn, so a very slow machine takes longer than 42 seconds.

## Where it runs

Full runs in brs-engine 2.7.3 in Chromium gave the right number, at 17 to 51 pictures a second. That computer has no graphics chip, so these speeds say nothing about yours.

It has not been run on a real Roku. An Anbernic RG35XX SP has no emulator for it.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and tune were all made for this game. It isn't made or approved by Roku.

No library is in the file.
