# GameCube Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download GameCube Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/gamecube/GameCube%20Benchmark.zip)** (1750 KB, for a GameCube)

The [Dreamcast version](../dreamcast/) of PurMark on this console: its scenes, figures, camera, colors, order, timing and music, 640 by 480, 60 pictures a second in every scene.
It plays by itself, needs no button and stays on its result page. A run takes about 46 seconds at full speed.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it takes 42 seconds.
SAME RUN CHECK has to be **DF72F8B4**. Results of different versions can't be compared.

![The title page, the four scenes and the result page](pictures.png)

## What is different from the Dreamcast, because this console can't do it
- The processor turns and lights every point, as the Dreamcast's does; the GameCube's graphics chip draws them.
- The GameCube's chip can't make shadows out of closed solids by itself. The same solids are counted in its see-through channel.
- The GameCube's chip can't sort see-through things by itself. They are drawn from far to near, a whole strip at a time.
- No clock that keeps real time in an emulator and nothing kept on a memory card: the result page counts GAME FPS in the console's own time, like the arcade boards, and has no score.

## Checked
Dolphin as a libretro core on a computer without a graphics chip: check number DF72F8B4, 42.01 s for the four scenes, 60 new pictures a second in each, sound -20/-20/-20/-20 LUFS. **Version 2 ran on an Anbernic RG35XX SP** on 2026-12-27, in performance mode, in a test build of Dolphin, and was too slow: about 43 % speed, about 97 seconds where full speed is 42, with the right check number DF72F8B4. It has not been run on a real GameCube.

## Build
`bash source/build.sh "GameCube Benchmark.dol"` with devkitPro installed, or with Docker alone. It is made from the Dreamcast's files with `tools/pm3 game gamecube`.
