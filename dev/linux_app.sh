#!/bin/sh
# Makes build/linux/usr, which has Limen Code as Linux's programs are laid out.
# It runs from anywhere: build/linux/usr/bin/limen-code. dev/release/linux.sh
# makes packages of it.
#   sh dev/linux_app.sh      LIMEN=path/to/limen for another limen
# Takes a C compiler and GTK 4's headers (libgtk-4-dev, gtk4-devel or gtk4).
set -e
cd "$(dirname "$0")/.."
. dev/limen.sh
usr=build/linux/usr
rm -rf "${usr:?}"
lib=$usr/lib/limen-code
mkdir -p "$usr/bin" "$lib/runner" "$usr/share/applications" "$usr/share/doc/limen-code"

"$limen" build $grants limen_code.lmn -o "$lib/limen-code"
# what these are for: dev/mac_app.sh
"$limen" build runner.lmn -o "$lib/runner/limen-code-runner"
"$limen" build seat.lmn -o "$lib/runner/limen-code-seat"
strip "$lib/limen-code" "$lib/runner/limen-code-runner" "$lib/runner/limen-code-seat"
for f in start run in talk notify render speak seat; do install -m 755 "dev/app/$f" "$lib/runner/"; done
install -m 755 dev/app/limen-code "$lib/open"
ln -s ../lib/limen-code/open "$usr/bin/limen-code"

install -m 644 dev/linux/limen-code.desktop "$usr/share/applications/"
mkdir -p "$usr/share/icons/hicolor/scalable/apps"
install -m 644 dev/linux/limen-code.svg "$usr/share/icons/hicolor/scalable/apps/"
install -m 644 LICENSE assets/JetBrainsMono-OFL.txt "$usr/share/doc/limen-code/"
echo "$usr"
