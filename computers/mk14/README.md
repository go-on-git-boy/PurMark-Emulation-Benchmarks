# MK14 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download MK14 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/mk14/MK14%20Benchmark.zip)** (5 KB, for the kit computer Science of Cambridge MK14 of 1978 with its picture card and 2 KB of memory, in MAME)

Unpack the zip into an empty folder, but leave `mk14vdu.zip` inside it packed. Start MAME in that folder:

```sh
mame mk14vdu -rompath . -skip_gameinfo -autoboot_script "start in MAME.lua" -autoboot_delay 0
```

If MAME waits with a warning, press a key.

**The file name `mk14vdu.zip` belongs to another thing.** MAME looks for the computer's control program and letters under this name. Ours holds only our own control program and our own letters, because the game needs that place. MAME warns about wrong check sums for that reason. Nothing of the maker's is inside, and no system file is needed. **If you have a real file with this name, keep it, and don't put ours in its place.** With ours, the keys and digits of the MK14 do nothing.

**For emulators only.**

It plays by itself, needs no button, and stays on its last picture. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) until the check number appears.** At full speed it is 42 seconds.

![The title page, the four scenes and the result](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines and hills, your own craft, two others, two clouds |
| RACE | a bending road drawn line by line, hills, three cars and your own craft |
| CROWD | 12 figures that run and jump on two floors |
| BATTLE | a maze, a ray for each of 16 columns, one robot |

The picture has 64 by 32 blocks in black and white, with 16 lines of letters above. Each scene lasts about 10.5 seconds at full speed and always has the same number of pictures: 19, 17, 24 and 10. The whole game fits into 2 KB of memory.

Sound: a short tone at the beginning of each scene. Nobody has listened to its sound yet, only its loudness was measured.

**The one or two pictures a second are what the emulated computer can draw. They don't mean that the emulator is slow.**

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures a second at full speed: 1.8, 1.6, 2.3 and 1.0. **These numbers are fixed,** because the computer has no clock. Only your watch shows the speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `9C37C372`** and the same number stands beside RIGHT. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in MAME 0.264 and MAME 0.289 on computers gave the right number.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: about 42 seconds from the first scene to the result page, full speed is 42, with 36 % of one processor core on average, in MAME.

It has not been run on a real MK14.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh mk14-benchmark.bin` with python3. This gives exactly the program and the `mk14vdu.zip` in the download. The assembler and the control program are our own.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze and tones were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Science of Cambridge.

No library is linked in.
