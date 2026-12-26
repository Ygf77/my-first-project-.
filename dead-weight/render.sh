#!/bin/bash
# render.sh WORK : the EffectCraft edit -> WORK/f/%05d.png, resumable. FROM= TO= JOBS=
cd "$(dirname "$0")"; export W=$1 EC=${EC:-/home/user/storytold/effectcraft/target/release/effectcraft-cli}; mkdir -p $W/f $W/tmp
"$EC" script comp/film.jsx --empty --save-as $W/film.ecproj | tail -1
piece() { a=$1; n=16; miss=0; for ((i=a;i<a+n;i++)); do [ -s "$(printf $W/f/%05d.png $i)" ] || miss=1; done; [ $miss = 0 ] && return 0
  d=$W/tmp/$a; rm -rf $d; mkdir -p $d; s=$(python3 -c "print($a/24)"); e=$(python3 -c "print(($a+$n)/24)")
  if "$EC" render --project $W/film.ecproj --comp FILM --start $s --end $e --format png --audio off --out "$d/f_[#####].png" > $d.log 2>&1 && [ $(ls $d/*.png | wc -l) = $n ]; then i=$a; for f in $d/*.png; do mv "$f" "$(printf $W/f/%05d.png $i)"; i=$((i+1)); done; else echo "FAILED $a: $(tail -1 $d.log)"; fi; }
export -f piece; seq ${FROM:-0} 16 ${TO:-1391} | xargs -P ${JOBS:-2} -I{} bash -c 'piece {}'; echo "frames $(ls $W/f/*.png | wc -l)"
# then: src/iron.py (Blender) for each big word -> WORK/iron, src/depth.py for the frames where words stand behind something,
# src/lyrics.py WORK/f WORK/g WORK/dep WORK/iron, src/song.py RAW.mkv MIX.wav, and ffmpeg to join WORK/g with the mix.
