#!/bin/sh
# Renders FILM in three parallel parts as PNG frames, then joins them with the score.
cd "$(dirname "$0")"; EC=${EC:-/home/user/storytold/effectcraft/target/release/effectcraft-cli}; mkdir -p frames
for p in "a 0 16" "b 16 32" "c 32 48"; do set -- $p; mkdir -p frames/$1; "$EC" render --project film.ecproj --comp FILM --start $2 --end $3 --format png --audio off --out "frames/$1/f_[#####].png" --progress > frames/$1.log 2>&1 & done; wait
rm -rf frames/all; mkdir frames/all; n=0; for f in frames/a/*.png frames/b/*.png frames/c/*.png; do ln -s "$PWD/$f" "$(printf 'frames/all/%05d.png' $n)"; n=$((n+1)); done; echo "frames $n"
ffmpeg -y -loglevel error -framerate 30 -i frames/all/%05d.png -i score.wav -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart -t 48 film.mp4; echo "ffmpeg $?"
