#!/bin/bash
# bts.sh WORK : the breakdown reel (3D above, film below), film frames 843-1465. Resumable. ARMF = raw Blender frames, ARMM = its mesh (DUMP=... src/arm.py 1230 1446 x)
cd "$(dirname "$0")"; W=$1; export ARMF=${ARMF:-$W/armf} ARMM=${ARMM:-$W/armm.npz} LP_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for q in "stair 843 910" "release 911 1013" "arm 1014 1211" "eye 1212 1313" "sky 1314 1465"; do set -- $q; for ((i=$2;i<=$3;i+=40)); do e=$((i+39)); echo $1 $i $((e<$3?e:$3)) $W/b3; done; done | xargs -P 4 -L 1 python3 src/bts3d.py
[ $(ls $W/b3/raw | wc -l) = 623 ] || { echo "3D frames missing"; exit 1; }
seq 843 40 1465 | xargs -P 4 -I{} bash -c 'n=$((1466-{})); ${LYPY:-python3} src/bts.py '$W'/b3 '$W'/g '$W'/bts {} $((n<40?n:40))'
[ $(ls $W/bts | wc -l) = 623 ] || { echo "frames missing"; exit 1; }
ffmpeg -y -loglevel error -framerate 30 -start_number 843 -i $W/bts/%05d.jpg -ss 28.1 -t 20.767 -i score.wav -af "afade=t=in:d=0.03,afade=t=out:st=20.4:d=0.36" -c:v libx264 -preset medium -crf 18 -maxrate 16M -bufsize 32M -vf "scale=out_color_matrix=bt709:out_range=tv" -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags +faststart -t 20.767 reels/2-breakdown.mp4
