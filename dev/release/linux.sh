#!/bin/sh
# Makes the Linux packages in dist/, a .deb and a tarball for each kind of
# machine, in a container (Docker):
#   sh dev/release/linux.sh [arm64|amd64]
# Takes Limen's own .debs of the version in dev/limen.sh, or later, in dist/:
#   gh release download v0.9.30 --repo AlfonsoCampodonico/homebrew-limen --pattern '*.deb' --dir dist
set -e
cd "$(dirname "$0")/../.."
for a in ${1:-arm64 amd64}; do
  docker build --platform "linux/$a" -t "limen-code-$a" - < dev/linux/Dockerfile
  docker run --rm --platform "linux/$a" -e OWNER="$(id -u):$(id -g)" -v "$PWD:/src" "limen-code-$a" sh dev/linux/pack.sh
done
ls -l dist
