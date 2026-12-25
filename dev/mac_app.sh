#!/bin/sh
# Makes build/Limen Code.app, on a Mac.
#   sh dev/mac_app.sh        LIMEN=path/to/limen for another limen
set -e
cd "$(dirname "$0")/.."
limen=${LIMEN:-limen}
app="build/Limen Code.app"
version=$(sed -n 's/^version = "\(.*\)"/\1/p' limen.toml)
rm -rf "$app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"

# All it may ever do: a window, the folder picked in the system's dialog, and
# the clipboard to copy to. The Finder starts an app without arguments, so
# these are built into the program, or before limen could do that given to it
# by a small script.
grants="--grant ui=window --grant ui=files --grant ui=clipboard"
if "$limen" build --help 2>&1 | grep -q -e --grant; then
  "$limen" build $grants limen_code.lmn -o "$app/Contents/MacOS/limen-code"
else
  "$limen" build limen_code.lmn -o "$app/Contents/MacOS/limen-code-program"
  printf '#!/bin/sh\nexec "$(dirname "$0")/limen-code-program" %s\n' "$grants" > "$app/Contents/MacOS/limen-code"
  chmod +x "$app/Contents/MacOS/limen-code"
fi

icons=build/icon.iconset
rm -rf "$icons" && mkdir -p "$icons"
for size in 16 32 128 256 512; do
  sips -z $size $size assets/icon.png --out "$icons/icon_${size}x$size.png" > /dev/null
  sips -z $((size * 2)) $((size * 2)) assets/icon.png --out "$icons/icon_${size}x$size@2x.png" > /dev/null
done
iconutil -c icns "$icons" -o "$app/Contents/Resources/icon.icns"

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
</dict></plist>
END
# signed for this Mac only: not notarised
codesign --force --deep --sign - "$app"
echo "$app"
