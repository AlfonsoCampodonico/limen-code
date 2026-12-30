#!/bin/sh
# Makes dist/limen-code-VERSION-macos-arm64.dmg, on a Mac with Apple silicon:
#   SIGN="Developer ID Application: NAME (TEAM)" sh dev/release/macos.sh
#   TRY=1 sh dev/release/macos.sh    not signed nor notarised, to try the rest;
#                                    its name ends in -try
# Signing takes a Developer ID certificate in the keychain, which comes with
# Apple's paid developer membership, and notarising a password kept once with
#   xcrun notarytool store-credentials limen-code --apple-id ID --team-id TEAM
# (NOTARY has another name for it).
set -e
cd "$(dirname "$0")/../.."
if [ -z "$TRY" ]; then
  [ -n "$SIGN" ] || { echo "macos.sh: set SIGN to one of these, or TRY=1:" >&2; security find-identity -v -p codesigning >&2; exit 1; }
  xcrun notarytool history --keychain-profile "${NOTARY:-limen-code}" > /dev/null ||
    { echo "macos.sh: no notary password; see the top of this file" >&2; exit 1; }
else
  SIGN=
fi
export SIGN
# never one with this Mac's own folders built into it
unset AGENTS
# the oldest macOS that Limen's windows run on
export MACOSX_DEPLOYMENT_TARGET=14.0
sh dev/mac_app.sh
. dev/limen.sh
app="build/Limen Code.app"
for f in "$app/Contents/MacOS/limen-code-window" "$app/Contents/Resources/runner/limen-code-runner" "$app/Contents/Resources/runner/limen-code-seat"; do
  if otool -L "$f" | grep -E '/(opt/homebrew|usr/local)/'; then
    echo "macos.sh: $f needs a library that others do not have" >&2
    exit 1
  fi
done

dmg=dist/limen-code-$version-macos-arm64${TRY:+-try}.dmg
mkdir -p dist
rm -f "$dmg"
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
notary() {
  xcrun notarytool submit "$1" --keychain-profile "${NOTARY:-limen-code}" --wait --output-format json > "$stage/said.json"
  cat "$stage/said.json"
  if [ "$(plutil -extract status raw "$stage/said.json")" != Accepted ]; then
    xcrun notarytool log "$(plutil -extract id raw "$stage/said.json")" --keychain-profile "${NOTARY:-limen-code}" >&2
    exit 1
  fi
}
if [ -z "$TRY" ]; then
  # the app has its own ticket, so that it opens with no network when it was
  # taken out of the image
  ditto -c -k --keepParent "$app" "$stage/app.zip"
  notary "$stage/app.zip"
  xcrun stapler staple "$app"
fi
mkdir "$stage/image"
ditto "$app" "$stage/image/Limen Code.app"
ln -s /Applications "$stage/image/Applications"
hdiutil create -quiet -volname "Limen Code" -srcfolder "$stage/image" -format ULFO "$dmg"
if [ -z "$TRY" ]; then
  codesign --timestamp --sign "$SIGN" "$dmg"
  notary "$dmg"
  xcrun stapler staple "$dmg"
  # as a Mac that downloads it looks at them
  spctl --assess --type execute --verbose "$app"
  spctl --assess --type open --context context:primary-signature --verbose "$dmg"
fi
hdiutil verify -quiet "$dmg"
ls -l "$dmg"
