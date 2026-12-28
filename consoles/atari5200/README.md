# Atari 5200 Benchmark, version 3

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Atari 5200 Benchmark.a52](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/atari5200/Atari%205200%20Benchmark.a52)** (32 KB)

PurMark on the Atari 5200: the [Dreamcast version](../dreamcast/)'s scenes, figures, places and order in clean pixel art, **with flat colors and simpler movers**.

It plays by itself, needs no button, and stays on its result page. No system file is needed.

**Take the time with a watch, from the first picture of FLIGHT to the result page.** At full speed it takes 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What happens |
|---|---|
| FLIGHT | a cat falls upward out of its own mouth |
| RACE | every car is driven by a smaller car, on a tongue |
| CROWD | the microphone tells the jokes, the comedian is its stand |
| BATTLE | the band plays at its own funeral, cats hang on the strings |

New pictures of the game a second: 20, 20, 10 and 7.5 (Dreamcast: 60).

<details>
<summary><b>What differs from the Dreamcast version</b></summary>

- 160 x 192 points, 4 colors on a line. No textures, shading, mist or light beams.
- The camera stands still.
- The cars are small flat shapes without drivers, and cats and kittens are simplified.
- A short blank between the scenes. The music is notes for the sound chip.

</details>

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FPS, LOWEST:** pictures a second in the console's own time, **not the speed of the emulator**.
- **Check number:** made from everything that moves. **Version 3 has to show `662C769A`**, and "as it should be". It is the same number as in version 2 because the moving things are the same, but **results of the two versions can't be compared**: they draw other things.

## Where it runs

- Full runs on a computer gave the right number in a5200 (x86 and arm64) and in Atari800 (x86, 5200 mode, which has a much darker palette).
- **Version 3 ran on an Anbernic RG35XX SP** on 2026-12-27, in performance mode, with the right check number. The player reported no slowdown. Version 2 ran on an Anbernic RG35XX SP, with the right check number: 42.3 seconds instead of 42.
- It has not been run on real hardware. Nobody has listened to it yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh out.a52` with the llvm-mos compiler (`LLVM_MOS` names its folder). This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The pictures, letters, sounds and program were made for this game, and the notes follow "RIFFAGE" by go-on-git-boy. No start program or logo of the console's maker is in it, and the game isn't made or approved by Atari.

One part by others is linked into it: small helpers of the llvm-mos compiler, under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
