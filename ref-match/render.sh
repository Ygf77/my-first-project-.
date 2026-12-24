#!/bin/bash
# Renders FILM in 20-frame pieces, two at a time (a fresh process per piece keeps memory low).
# Finished frames are kept, so it can be stopped and run again. Delete frames/all to start over.
cd "$(dirname "$0")"; export EC=${EC:-/home/user/storytold/effectcraft/target/release/effectcraft-cli}; mkdir -p frames/all frames/tmp
piece() { a=$1; n=20; miss=0; for ((i=a;i<a+n;i++)); do [ -s "$(printf 'frames/all/%05d.png' $i)" ] || miss=1; done; [ $miss = 0 ] && return 0
  d=frames/tmp/$a; mkdir -p $d; s=$(python3 -c "print($a/30)"); e=$(python3 -c "print(($a+$n)/30)")
  if "$EC" render --project film.ecproj --comp FILM --start $s --end $e --format png --audio off --out "$d/f_[#####].png" > $d.log 2>&1 && [ $(ls $d/*.png | wc -l) = $n ]; then i=$a; for f in $d/*.png; do mv "$f" "$(printf 'frames/all/%05d.png' $i)"; i=$((i+1)); done; echo "ok $a"; else echo "FAILED $a: $(ls $d | wc -l) frames, $(tail -1 $d.log)"; fi; }
export -f piece; seq 0 20 1420 | xargs -P ${JOBS:-2} -I{} bash -c 'piece {}'
c=$(ls frames/all/*.png | wc -l); echo "frames $c"; [ $c = 1440 ] || { echo "INCOMPLETE, run again"; exit 1; }
ffmpeg -y -loglevel error -framerate 30 -i frames/all/%05d.png -i score.wav -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart -t 48 film.mp4; echo "ffmpeg $?"
