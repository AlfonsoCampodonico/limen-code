#!/bin/sh
# Pictures of the app's window on a Mac, in build/pictures, light and dark:
#   sh dev/pictures.sh LIMEN_LANG_CHECKOUT REPO
set -e
cd "$(dirname "$0")/.."
limen=$(command -v "${LIMEN:-limen}") drive=$1/dev/ui/drive.sh repo=$2
mkdir -p build/pictures
for look in light dark; do
  # the first change; one column; the last commit
  UI_LOOK=$look UI_BEHIND=1 UI_SHOT="$PWD/build/pictures/$look" sh "$drive" "$limen" limen_code.lmn \
    "2500 s 1;3500 p;3700 b Side by side;4500 p;4700 b History;5200 s 0;6500 p;7500 q" --grant "fs=$repo:ro"
done
ls build/pictures
