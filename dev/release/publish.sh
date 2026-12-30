#!/bin/sh
# Publishes what macos.sh and linux.sh made of the tag that is checked out:
#   sh dev/release/publish.sh          says what it would do, and changes nothing
#   sh dev/release/publish.sh --yes    does it
# A release on GitHub with the files in dist/, and then the cask in the Homebrew
# tap. The notes are dist/notes-VERSION.md. Takes `gh`, signed in.
set -e
cd "$(dirname "$0")/../.."
die() { echo "publish.sh: $*" >&2; exit 1; }
version=$(sed -n 's/^version = "\(.*\)"/\1/p' limen.toml)
tag=v$version
repo=AlfonsoCampodonico/limen-code
tap=AlfonsoCampodonico/homebrew-limen
[ "$(git rev-parse HEAD)" = "$(git rev-parse -q --verify "$tag^{commit}")" ] || die "check out $tag first"
git diff --quiet HEAD -- || die "there are changes that are not committed"
[ "$(git ls-remote origin "refs/tags/$tag^{}" "refs/tags/$tag" | cut -f1 | tail -1)" = "$(git rev-parse HEAD)" ] || die "push $tag first"
notes=dist/notes-$version.md
[ -s "$notes" ] || die "no notes at $notes"
dmg=limen-code-$version-macos-arm64.dmg
files="$dmg limen-code_${version}_amd64.deb limen-code_${version}_arm64.deb
limen-code-$version-linux-amd64.tar.gz limen-code-$version-linux-arm64.tar.gz"
for f in $files; do [ -s "dist/$f" ] || die "dist/$f is missing"; done
xcrun stapler validate -q "dist/$dmg" || die "$dmg is not notarised"
# shellcheck disable=SC2086
(cd dist && shasum -a 256 $files > SHA256SUMS)
cat dist/SHA256SUMS
if gh release view "$tag" --repo "$repo" > /dev/null 2>&1; then die "$repo already has a release $tag"; fi

d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
gh repo clone "$tap" "$d/tap" -- --quiet
mkdir -p "$d/tap/Casks"
sha=$(awk -v f="$dmg" '$2 == f { print $1 }' dist/SHA256SUMS)
sed -e "s/VERSION/$version/" -e "s/SHA256/$sha/" dev/release/limen-code.rb > "$d/tap/Casks/limen-code.rb"
git -C "$d/tap" add -A
git -C "$d/tap" --no-pager diff --cached

if [ "$1" != --yes ]; then
  echo "publish.sh --yes creates the release $tag on $repo with these files, and pushes the cask above to $tap"
  exit
fi
# shellcheck disable=SC2086
(cd dist && gh release create "$tag" --repo "$repo" --verify-tag --title "Limen Code $version" --notes-file "notes-$version.md" $files SHA256SUMS)
git -C "$d/tap" commit --quiet -m "limen-code $version"
git -C "$d/tap" push --quiet origin HEAD
echo "published. For apt, in limen-lang: LIMEN_APT_DIST=$PWD/dist dev/release/apt.sh --package limen-code $version"
