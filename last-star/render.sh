#!/bin/bash
# render.sh WORK : everything after the shots exist -> clips, EffectCraft film, final mp4. Resumable.
cd "$(dirname "$0")"; W=$1; export EC=${EC:-/home/user/storytold/effectcraft/target/release/effectcraft-cli} W
enc() { n=$1; a=$(ls $W/w/$n | head -1); a=$((10#${a%.jpg})); ffmpeg -y -loglevel error -framerate 30 -start_number $a -i $W/w/$n/%05d.jpg -c:v libx264 -crf 12 -preset fast -g 15 -threads 2 -vf "scale=out_color_matrix=bt709:out_range=tv,setsar=1" -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 clips/$n.mp4 && echo "clip $n $(ls $W/w/$n | wc -l)"; }
export -f enc; mkdir -p clips $W/f $W/tmp; for n in $(ls $W/w); do [ clips/$n.mp4 -nt $W/w/$n ] || echo $n; done | xargs -r -P 2 -I{} bash -c 'enc {}'
[ -d $W/w/card ] || { python3 src/card.py $W/w/card; enc card; }; python3 src/cuts.py; "$EC" script comp/film.jsx --empty --save-as film.ecproj | tail -1
piece() { a=$1; n=20; miss=0; for ((i=a;i<a+n;i++)); do [ -s "$(printf $W/f/%05d.png $i)" ] || miss=1; done; [ $miss = 0 ] && return 0
  d=$W/tmp/$a; rm -rf $d; mkdir -p $d; s=$(python3 -c "print($a/30)"); e=$(python3 -c "print(($a+$n)/30)")
  if "$EC" render --project film.ecproj --comp FILM --start $s --end $e --format png --audio off --out "$d/f_[#####].png" > $d.log 2>&1 && [ $(ls $d/*.png | wc -l) = $n ]; then i=$a; for f in $d/*.png; do mv "$f" "$(printf $W/f/%05d.png $i)"; i=$((i+1)); done; else echo "FAILED $a: $(tail -1 $d.log)"; fi; }
export -f piece; seq ${FROM:-0} 20 ${TO:-1700} | xargs -P ${JOBS:-2} -I{} bash -c 'piece {}'
[ "$ONLY" = film ] && exit 0; c=$(ls $W/f/*.png | wc -l); echo "frames $c"; [ $c = 1720 ] || exit 1
# the words of the song, over the finished picture
matte() { [ -d $W/matte/$1 ] || MREF=$2 MATTE=$3 NS=2 python3 src/gl.py $1 $4 $5 $W/matte/$1; }   # what stands in front of the words
matte forest 435 17 398 480; matte giants 510 8.2 488 590; matte stair 865 14 840 915; matte release 940 12 905 950; matte sky 1420 7.6 1370 1590
PY=${LYPY:-python3}; mkdir -p $W/g; seq 0 60 1719 | xargs -P ${JOBS:-2} -I{} $PY src/lyrics.py $W/f $W/g $W/matte {} 60
[ $(ls $W/g/*.jpg | wc -l) = 1720 ] || { echo "words missing"; exit 1; }
ffmpeg -y -loglevel error -framerate 30 -i $W/g/%05d.jpg -i score.wav -c:v libx264 -preset slow -crf 19 -maxrate 14M -bufsize 28M -vf "scale=out_color_matrix=bt709:out_range=tv" -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags +faststart -t 57.333 the-last-star-v3.mp4; ls -la the-last-star-v3.mp4
