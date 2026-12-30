# Releasing Limen Code

Three things to install from: a disk image for macOS, signed and notarised by
Apple, a cask in the Homebrew tap that installs and updates the same image, and
a `.deb` and a tarball for Linux, on amd64 and arm64.

```sh
git tag v0.18.0 && git push origin v0.18.0       # `version` in limen.toml
gh release download v0.9.30 --repo AlfonsoCampodonico/homebrew-limen --pattern '*.deb' --dir dist
sh dev/release/linux.sh                          # Docker; dist/*.deb and dist/*.tar.gz
SIGN="Developer ID Application: …" sh dev/release/macos.sh    # dist/*.dmg
$EDITOR dist/notes-0.18.0.md
sh dev/release/publish.sh                        # shows what it would do
sh dev/release/publish.sh --yes                  # the GitHub release and the cask
```

The packages for Linux wait for the Limen after 0.9.30, which has keys with Ctrl in
a terminal and the app's own font for code there: raise `need` in `dev/limen.sh`
and the line above then.

Then the `.deb`s go to Limen's apt repository, from limen-lang:

```sh
LIMEN_APT_DIST=PATH/TO/limen-code/dist dev/release/apt.sh --package limen-code 0.18.0
```

Everything before `publish.sh --yes` stays on the machine, but for what Apple's
notary is sent. An image to try that is neither signed nor notarised comes from
`TRY=1 sh dev/release/macos.sh`.

## Once

Signing takes Apple's paid developer membership:

1. At developer.apple.com, *Certificates*, make a *Developer ID Application*
   certificate, from a request that Keychain Access makes, and open it on the Mac.
   `security find-identity -v -p codesigning` then lists it, by the name for `SIGN`.
2. At account.apple.com make an app-specific password, and keep it for the notary.
   The command asks for it:
   `xcrun notarytool store-credentials limen-code --apple-id ID --team-id TEAM`

## With the first one

The README tells how to build the app. Once there is something to install, this
goes before that:

> ## Install
>
> On a Mac with Apple silicon and macOS 14 or later:
>
> ```sh
> brew install --cask AlfonsoCampodonico/limen/limen-code
> ```
>
> and later `brew upgrade --cask limen-code`. Or take the disk image from the
> [releases](https://github.com/AlfonsoCampodonico/limen-code/releases/latest),
> and drag Limen Code to Applications.
>
> On Linux, in a Wayland session: with
> [Limen's apt repository](https://alfonsocampodonico.github.io/limen-apt),
> `sudo apt install limen-code`, on Ubuntu 24.04 or Debian 13 and later. Elsewhere,
> with GTK 4.10 or later, unpack the tarball from the releases, and run its `install.sh`.
