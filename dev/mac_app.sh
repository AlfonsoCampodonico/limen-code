#!/bin/sh
# Makes build/Limen Code.app, on a Mac.
#   sh dev/mac_app.sh        LIMEN=path/to/limen for another limen
#   AGENTS=1 sh dev/mac_app.sh   an app that can always read the sessions of
#                                Claude Code, Codex and OpenCode on this Mac,
#                                and need not ask for their folders each time
# With SIGN="Developer ID Application: …" it is signed to be given to others,
# which dev/release/macos.sh does.
set -e
cd "$(dirname "$0")/.."
app="build/Limen Code.app"
. dev/limen.sh
rm -rf "$app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
# Apple's notary takes only what has a time stamp and the hardened runtime
sign() {
  if [ -n "$SIGN" ]; then codesign --force --timestamp --options runtime --sign "$SIGN" "$@"
  else codesign --force --sign - "$@"; fi
}

if [ -n "$AGENTS" ]; then
  for f in "claude=$HOME/.claude/projects" "claude_open=$HOME/.claude/sessions" \
           "codex=$HOME/.codex/sessions" "opencode=$HOME/.local/share/opencode"; do
    case $f in *" "*) echo "left out, for the space in it: $f" >&2; continue ;; esac
    [ -d "${f#*=}" ] && grants="$grants --grant folder=$f:ro"
  done
fi
"$limen" build $grants limen_code.lmn -o "$app/Contents/MacOS/limen-code-window"

# Beside it goes the program that starts others: git, the agents that are
# replied to, and what shows a notification. It has its grants from the script
# that starts it, as one that is built with them can't leave the sandbox.
runner="$app/Contents/Resources/runner"
mkdir -p "$runner"
"$limen" build runner.lmn -o "$runner/limen-code-runner"
sign --entitlements dev/release/limen-code.entitlements "$runner/limen-code-runner"
# and what a terminal's shell starts as
"$limen" build seat.lmn -o "$runner/limen-code-seat"
sign "$runner/limen-code-seat"
cp dev/app/start dev/app/run dev/app/in dev/app/talk dev/app/notify dev/app/render dev/app/speak dev/app/seat "$runner/"
cp dev/app/limen-code "$app/Contents/MacOS/"
chmod +x "$runner"/* "$app/Contents/MacOS/limen-code"

icons=build/icon.iconset
rm -rf "$icons" && mkdir -p "$icons"
for size in 16 32 128 256 512; do
  sips -z $size $size assets/icon.png --out "$icons/icon_${size}x$size.png" > /dev/null
  sips -z $((size * 2)) $((size * 2)) assets/icon.png --out "$icons/icon_${size}x$size@2x.png" > /dev/null
done
iconutil -c icns "$icons" -o "$app/Contents/Resources/icon.icns"

# the macOS that it was built for, when that is not this Mac's own
oldest=${MACOSX_DEPLOYMENT_TARGET:+"  <key>LSMinimumSystemVersion</key><string>$MACOSX_DEPLOYMENT_TARGET</string>"}
cat > "$app/Contents/Info.plist" <<END
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleIdentifier</key><string>org.limen-lang.code</string>
  <key>CFBundleName</key><string>Limen Code</string>
  <key>CFBundleDisplayName</key><string>Limen Code</string>
  <key>CFBundleExecutable</key><string>limen-code</string>
  <key>CFBundleIconFile</key><string>icon</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleInfoDictionaryVersion</key><string>6.0</string>
  <key>CFBundleShortVersionString</key><string>$version</string>
  <key>CFBundleVersion</key><string>$version</string>
  <key>LSApplicationCategoryType</key><string>public.app-category.developer-tools</string>
  <key>LSArchitecturePriority</key><array><string>arm64</string></array>
  <key>NSHighResolutionCapable</key><true/>
  <key>NSAppleEventsUsageDescription</key><string>A program in one of Limen Code's terminals wants to control another app.</string>
$oldest
</dict></plist>
END
# from the inside out. Without SIGN it is for this Mac only: not notarised
sign --entitlements dev/release/limen-code.entitlements "$app/Contents/MacOS/limen-code-window"
sign "$app"
codesign --verify --strict --deep "$app"
echo "$app"
