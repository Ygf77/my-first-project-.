#!/bin/sh
# contact sheet of preview stills
cd "$(dirname "$0")/preview" && ffmpeg -y -loglevel error -pattern_type glob -i 'b*.jpg' -vf "scale=400:-1,tile=${1:-4}x${2:-2}:padding=6" -frames:v 1 sheet.jpg
