#!/bin/bash
# music.sh silent.mp4 final.mp4 dur  -> adds music bed (no voiceover), -14 LUFS
ffmpeg -v error -y -i "$1" -stream_loop -1 -i "$(dirname "$0")/assets/music.mp3" -filter_complex "[1:a]atrim=0:$3,volume=0.9,afade=t=in:st=0:d=0.4,afade=t=out:st=$(python3 -c "print($3-1.5)"):d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$2"
