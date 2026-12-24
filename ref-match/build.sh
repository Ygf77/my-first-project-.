#!/bin/sh
# ./build.sh  -> film.ecproj ; needs effectcraft-cli
cd "$(dirname "$0")"; EC=${EC:-/home/user/storytold/effectcraft/target/release/effectcraft-cli}; "$EC" script src/film.jsx --empty --save-as film.ecproj
