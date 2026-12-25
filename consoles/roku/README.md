# Roku Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Roku Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/roku/Roku%20Benchmark.zip)** (798 KB, for Roku's players and TV sets, and the emulator brs-engine)

**Don't unpack the download.** The zip is the whole app, and the emulator takes it as it is.

- **brs-engine**, for example its page BrightScript TV or its desktop program: open the zip as an app.
- **A real Roku** in developer mode should take the same zip on its web page for own apps. We haven't tried that.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures real time.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 120 turned pictures of ships, up to 240 see-through clouds of smoke, eight large clouds, three rows of hills |
| RACE | A road of 180 lines, up to six rectangles each, 80 cars, trees and signs from very small to very large, sorted by distance |
| CROWD | 300 people who walk, jump and look out for each other, 16 see-through lamps |
| BATTLE | A maze seen from inside: 320 rays calculated by the program, 320 stripes of the walls' pictures, 16 robots, 16 shots |
| Sound | A tune of 10 seconds, started with each scene |

The app is written in BrightScript and draws with roScreen, the way 2D games on Roku are made, on 1280 by 720 points. Each scene has 630 steps, 60 a second. When the machine is late, pictures are left out, but no steps. At the latest every tenth step is drawn, so a very slow machine takes longer than 42 seconds.

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second of **real time**, and the fewest in one second. 60 is the most. |
| TIME FOR THE SCENES | Real seconds for the four scenes, 42.0 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `414FF0F3`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in brs-engine 2.7.3 in Chromium gave the right number, at 17 to 51 pictures a second. That computer has no graphics chip, so these speeds say nothing about yours.

It has not been run on a real Roku. An Anbernic RG35XX SP has no emulator for it. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` with python3 and Pillow 13.0. This gives exactly the file above. Another version of Pillow can draw the edges a little differently.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and tune were all made for this game. It isn't made or approved by Roku.

No library is in the file.
