#!/bin/sh
# Puts Limen Code in ~/.local, or in the folder that is given, such as
# /usr/local. Again with a newer one, it takes the older one's place.
#   ./install.sh [FOLDER]
#   ./install.sh --remove [FOLDER]
set -e
cd "$(dirname "$0")"
remove=
if [ "$1" = --remove ]; then remove=1; shift; fi
to=${1:-$HOME/.local}
case $to in /*) ;; *) echo "install.sh: give the whole path, not $to" >&2; exit 2 ;; esac
rm -rf "$to/lib/limen-code" "$to/share/doc/limen-code"
rm -f "$to/bin/limen-code" "$to/share/applications/limen-code.desktop" \
  "$to/share/icons/hicolor/scalable/apps/limen-code.svg"
if [ -n "$remove" ]; then echo "removed from $to"; exit; fi
mkdir -p "$to"
cp -R bin lib share "$to/"
# a desktop does not always look for programs in ~/.local/bin. In the entry's
# own terms a path with a space is quoted, and some signs have a \ before them
at=$(printf '%s' "$to/bin/limen-code" | sed 's/[\\"`$]/\\\\&/g; s/%/%%/g; s/[&|\\]/\\&/g')
sed "s|^Exec=.*|Exec=\"$at\"|" share/applications/limen-code.desktop > "$to/share/applications/limen-code.desktop"
echo "installed in $to; start it from the desktop, or with $to/bin/limen-code"
if command -v ldd > /dev/null && ldd "$to/lib/limen-code/limen-code" | grep "not found"; then
  echo "It needs GTK 4 too: apt install libgtk-4-1, dnf install gtk4 or pacman -S gtk4" >&2
  exit 1
fi
