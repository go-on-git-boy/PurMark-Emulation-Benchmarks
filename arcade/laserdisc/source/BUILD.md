# Build

`bash source/build.sh OUTFOLDER` makes the game program. For the film, build the Viper game with `-DFILM`, run it in MAME for 3300 pictures, and save each picture as `vi-N.ppm` and the sound as `vi.raw` (16 bit, stereo) in one folder. Then `bash source/build.sh OUTFOLDER THATFOLDER`. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.
