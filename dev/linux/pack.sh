#!/bin/sh
# In the container of dev/release/linux.sh: a .deb and a tarball in dist/.
# The Limen that builds them is dist/limen_*_ARCH.deb, or $LIMEN.
set -e
cd "$(dirname "$0")/../.."
arch=$(dpkg --print-architecture)
if [ -z "$LIMEN" ]; then
  dpkg-deb -x "$(ls -v dist/limen_*_"$arch".deb | tail -1)" /tmp/limen
  LIMEN=/tmp/limen/usr/bin/limen
fi
export LIMEN
sh dev/linux_app.sh
. dev/limen.sh
usr=build/linux/usr
lib=$usr/lib/limen-code
desktop-file-validate "$usr/share/applications/limen-code.desktop"

mkdir -p dist
name=limen-code-$version-linux-$arch
rm -rf "build/$name"
cp -a "$usr" "build/$name"
install -m 755 dev/linux/install.sh "build/$name/"
tar -C build --owner=0 --group=0 -czf "dist/$name.tar.gz" "$name"

root=build/deb
rm -rf "$root"
mkdir -p "$root/DEBIAN"
cp -a "$usr" "$root/usr"
cat > "$root/usr/share/doc/limen-code/copyright" <<END
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: Limen Code
Source: https://github.com/AlfonsoCampodonico/limen-code

Files: *
Copyright: 2026 Alfonso Campodonico
License: MIT
 The full text is in /usr/share/doc/limen-code/LICENSE. The letters in the
 program are JetBrains Mono, under the SIL Open Font License 1.1, which is in
 /usr/share/doc/limen-code/JetBrainsMono-OFL.txt.
END
# what the programs are linked with, by the packages that have it
mkdir -p build/debian && : > build/debian/control
needs=$(cd build && dpkg-shlibdeps -O -e"../$lib/limen-code" \
  -e"../$lib/runner/limen-code-runner" -e"../$lib/runner/limen-code-seat" | sed -n 's/^shlibs:Depends=//p')
[ -n "$needs" ]
cat > "$root/DEBIAN/control" <<END
Package: limen-code
Version: $version
Architecture: $arch
Maintainer: Limen <hello@limen-lang.org>
Installed-Size: $(du -sk "$root/usr" | cut -f1)
Depends: $needs, bash
Recommends: git, libnotify-bin
Suggests: gh
Section: devel
Priority: optional
Homepage: https://github.com/AlfonsoCampodonico/limen-code
Description: fast, simple desktop editor for git repositories
 Limen Code shows what changed in git repositories, side by side or in one
 column, and stages, commits and edits it. It has a git graph, terminals,
 pull requests from GitHub and the sessions of coding agents. It takes a
 Wayland session.
END
# xz, not Ubuntu's zstd: Debian 12's tools and apt_index.py read it
dpkg-deb -Zxz --build --root-owner-group "$root" "dist/limen-code_${version}_$arch.deb"
[ -z "$OWNER" ] || chown -R "$OWNER" build dist
