#!/bin/sh
# Makes repositories in several folders, for dev/compare.py to be run on each:
# worktrees, a bare repository with worktrees, submodules, borrowed objects.
#   sh dev/places.sh DIR; prints the folders, one a line
set -e
rm -rf "$1" && mkdir -p "$1" && cd "$1"
top=$(pwd -P)
export GIT_AUTHOR_NAME=A GIT_AUTHOR_EMAIL=a@example.com GIT_COMMITTER_NAME=A GIT_COMMITTER_EMAIL=a@example.com
git config --file "$top/config" protocol.file.allow always
git config --file "$top/config" commit.gpgsign false
git config --file "$top/config" init.defaultBranch main
export GIT_CONFIG_GLOBAL="$top/config"
{
  git init -q lib && cd lib && echo one > lib.txt && git add . && git commit -qm "lib one"
  echo two >> lib.txt && git commit -qam "lib two" && cd ..

  git init -q main && cd main && mkdir src && seq 1 50 > src/a.txt && echo '*.log' > .gitignore
  git add . && git commit -qm "first" && git tag v1 && git pack-refs --all
  echo '/private' >> .git/info/exclude
  git submodule --quiet add "$top/lib" libs/lib && git submodule --quiet add "$top/lib" clean && git submodule --quiet add "$top/lib" old
  git commit -qm "submodules"
  git worktree add -q ../feature -b feature
  git worktree add -q --detach .trees/inside v1
  git worktree add -q "../a folder" -b spaced
  git worktree add -q ../gone -b gone && rm -rf ../gone
  # a worktree as it is with worktree.useRelativePaths, which newer gits have
  git worktree add -q ../relative -b relative
  printf 'gitdir: ../main/.git/worktrees/relative\n' > ../relative/.git
  printf '../../../../relative/.git\n' > .git/worktrees/relative/gitdir
  echo changed >> libs/lib/lib.txt && git -C old checkout -q HEAD~1 && echo 51 >> src/a.txt && cd ..

  cd feature && git submodule --quiet update --init libs/lib
  echo 0 > src/a.txt && echo new > new.txt && git add new.txt && echo x > private && echo x > b.log && echo x > c.txt
  git commit -qm "in feature" && echo more >> new.txt && echo y > libs/lib/untracked && cd ..
  (cd relative && echo rel > rel.txt && git add . && git commit -qm "in relative" && echo rel > other.txt)

  git clone -q --bare main hub/.bare 2> /dev/null && printf 'gitdir: ./.bare\n' > hub/.git && echo note > hub/notes.txt
  git -C hub worktree add -q one feature && git -C hub worktree add -q -b two two && echo x >> hub/two/src/a.txt
  git clone -q --bare main plain.git 2> /dev/null

  git clone -q --shared main borrowed 2> /dev/null && cd borrowed && echo b > b.txt && git add . && git commit -qm "borrowed" && cd ..
} >&2
for d in main feature main/.trees/inside "a folder" relative main/libs/lib main/old feature/libs/lib hub hub/one hub/two plain.git borrowed; do
  echo "$top/$d"
done
