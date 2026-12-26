#!/bin/sh
# Pictures of the app's window on a Mac, in build/pictures, light and dark:
#   sh dev/pictures.sh LIMEN_LANG_CHECKOUT REPO
set -e
cd "$(dirname "$0")/.."
limen=$(command -v "${LIMEN:-limen}") drive=$1/dev/ui/drive.sh repo=$2
mkdir -p build/pictures
for look in light dark; do
  # the first change; one column; the tree of commits; the list of commands
  UI_LOOK=$look UI_BEHIND=1 UI_SHOT="$PWD/build/pictures/$look" sh "$drive" "$limen" limen_code.lmn \
    "2000 bSource Control;2500 s 1;3500 p;3700 bSide by Side;4500 p;4700 bGit Graph;6500 p;6700 mCommand Palette…;7500 p;8500 q" --grant "fs=$repo"
done
ls build/pictures
