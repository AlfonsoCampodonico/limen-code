# Limen Code

A desktop app for reading diffs, written in [Limen](https://github.com/AlfonsoCampodonico/limen-lang).
It opens a git repository and shows what changed: what is staged, what is
not, and every commit. macOS on Apple silicon comes first.

![A commit side by side, with the words that changed marked](docs/side-by-side.png)

![The same commit in one column, in the dark](docs/one-column-dark.png)

- Side by side or in one column, with the words that changed marked in their
  lines and code coloured for about 40 kinds of file.
- All of a commit's files in one scroll, with unchanged lines folded away. A
  press on a fold opens it, and one on a file's name shuts the file.
- History, the repository's files, and a search over each.
- It follows the folder: a file you save elsewhere is compared again.

It only reads. There is no editing, staging or committing.

## What it may do

A Limen program can do only what it is granted, and macOS's sandbox holds it
to that. This one is granted a window, the folder you pick in the system's
dialog, and the clipboard to copy to. It has no network and starts no other
program, `git` included: [git.lmn](git.lmn) reads `.git` itself, and
[diff.lmn](diff.lmn) compares the files.

## Build it

On a Mac with Apple's command line tools (`xcode-select --install`):

```sh
brew install AlfonsoCampodonico/limen/limen
sh dev/mac_app.sh        # makes build/Limen Code.app
open "build/Limen Code.app"
```

The app is signed for the Mac that built it, not notarised.

To start it on a repository from a terminal:

```sh
limen run limen_code.lmn --grant fs=PATH/TO/REPO:ro
```

## Keys

| Keys | |
|---|---|
| `n`, `p`, or ⌘↓, ⌘↑ | next and previous change |
| `]`, `[`, or ⌥⌘↓, ⌥⌘↑ | next and previous file |
| `j`, `k`, arrows, space, Home, End | scroll |
| ⌘1, ⌘2, ⌘3 | changes, history, files |
| ⌘P | go to a file |
| ⌘D | side by side or one column |
| ⌘E | whole files or only what is near a change |
| ⌘K | keep a tab: the next file opens beside it |
| ⌘C | copy what is selected, from one side only |
| ⌘+, ⌘− | text size |

## What it does not read yet

- Reftable refs, split indexes, objects borrowed from another repository,
  linked worktrees and submodules.
- Filters: with `core.autocrlf` or Git LFS, files can show as changed when git
  says they are not.
- Your global gitignore, and changes to a file's mode alone.

## Work on it

| File | |
|---|---|
| `limen_code.lmn` | starts the window and the worker |
| `app.lmn` | what the window shows and what each press does; no I/O |
| `work.lmn` | reads the disk, beside the window |
| `git.lmn`, `ignore.lmn` | repositories |
| `diff.lmn` | lines and words compared |
| `paint.lmn` | colours for code |
| `doc.lmn`, `draw.lmn` | rows, and how they are drawn |

```sh
for f in *.lmn; do limen test "$f"; done
limen build probe.lmn -o build/probe && python3 dev/compare.py REPO   # against git itself
```

[docs/PLAN.md](docs/PLAN.md) has the design and what comes next.

## Licence

[MIT](LICENSE). The letters are
[JetBrains Mono](https://www.jetbrains.com/lp/mono/), under the
[SIL Open Font License](assets/JetBrainsMono-OFL.txt).
