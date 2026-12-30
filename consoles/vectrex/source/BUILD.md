# Build

`bash source/build.sh "Vectrex Benchmark.vec"` on Ubuntu 24.04 with python3 and Python's own library. This gives exactly the file above.

`music.bin` is made with `python3 music.py arr2.npz music.bin 15` (needs numpy).

## Notes

- The pictures are line drawings laid out on the Dreamcast version's 640x480 picture (`art.py`), with its scenes, places and timing.
- The letters are drawn as lines too, because the console's own small letters come out broken in VecX. Short lines are drawn without waiting for the timer, so the title and result pages fit in one picture and do not flicker.
- A picture takes at most 45000 cycles, 33.3 pictures a second. So there is one colour (the console has no other), fewer cats and speakers, and BATTLE's lights are left out.
- The 40 moving rays of the check are split over two pictures, so the check number is the same as in version 2.
- Loudness at the emulator's output is about -20 LUFS in every part; the sounds in CROWD are 8 dB under the music.
