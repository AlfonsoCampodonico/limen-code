#!/bin/sh
# Makes a small repository with what is hard to read right, for dev/compare.py:
#   sh dev/hard_repo.sh DIR [sha1|sha256]
set -e
rm -rf "$1" && mkdir -p "$1" && cd "$1"
export GIT_AUTHOR_NAME=A GIT_AUTHOR_EMAIL=a@example.com GIT_COMMITTER_NAME=A GIT_COMMITTER_EMAIL=a@example.com
git init -q -b main --object-format="${2:-sha1}" .
git config commit.gpgsign false
mkdir -p src/deep "a folder" docs
seq 1 300 > src/numbers.txt
seq 1 80 > src/deep/moved.txt
printf 'no newline' > open.txt
printf 'caf\303\251\n' > 'a folder/café.txt'
printf '\000\001\002' > data.bin
ln -s src/numbers.txt link
printf '*.log\n/out/\n!keep.log\n' > .gitignore
printf 'secret\n' > docs/.gitignore
git add -A && git commit -qm "first"
git update-index --index-version 4
for i in 2 3 4; do seq $i 300 > src/numbers.txt; git commit -qam "edit $i"; done
git tag -a packed -m 'a tag of its own' HEAD~1
git gc -q
git tag -a loose -m 'and one in a file' && git tag plain HEAD~2 && git branch a/deep/one HEAD~3
git checkout -qb side && echo side > open.txt && echo came > came.txt && git add came.txt && git commit -qam "side"
git checkout -q main && echo main > open.txt && git commit -qam "main"
git merge -q side > /dev/null 2>&1 || true
git mv src/deep/moved.txt docs/moved.txt && echo more >> docs/moved.txt && git add docs/moved.txt
echo staged > new.txt && git add new.txt && echo and more >> new.txt
rm data.bin && ln -sf open.txt link
echo x > a.log && echo x > keep.log && mkdir out && echo x > out/x && echo x > docs/secret && echo x > docs/plain
mkdir inner && git -C inner init -q && echo x > inner/file
touch src/numbers.txt
