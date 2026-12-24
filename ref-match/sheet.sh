#!/bin/sh
# ./sheet.sh OUT.jpg COLS SIZE t1 t2 ...  -> contact sheet of FILM, 3 processes at a time
cd "$(dirname "$0")"; EC=${EC:-/home/user/storytold/effectcraft/target/release/effectcraft-cli}; O=$1; C=$2; Z=$3; shift 3; N=$#; D=$(mktemp -d); i=0
for t in "$@"; do printf '%03d %s\n' $i $t; i=$((i+1)); done | xargs -P 3 -L 1 sh -c '"$2" render-frame --project film.ecproj --comp FILM --time $4 --max-side $1 --out $0/$3.png >/dev/null 2>$0/$3.err || cat $0/$3.err' $D $Z "$EC"
ffmpeg -y -loglevel error -i $D/%03d.png -vf "tile=${C}x$(( (N+C-1)/C )):padding=4" -frames:v 1 $O; rm -r $D
