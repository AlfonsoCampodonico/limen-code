# Limen Code

A desktop editor for git repositories, written in
[Limen](https://github.com/AlfonsoCampodonico/limen-lang): fast, simple, and
made for looking at what changed. It has VSCode's layout and keys. macOS on
Apple silicon comes first.

![A commit side by side, with the words that changed marked](docs/side-by-side.png)

![The same commit in one column, in the dark](docs/one-column-dark.png)

![The git graph, with a commit unfolded](docs/git-graph.png)

- **Diffs** side by side or in one column, with the words that changed marked
  in their lines and code coloured for about 40 kinds of file. All of a
  commit's files are in one scroll, with unchanged lines folded away.
- **Write in a file, also inside its diff**, and see the diff change as you
  type. The old side is only to read. A file that was changed elsewhere
  meanwhile is not written over without asking.
- **Git graph**: every branch, tag and merge as a tree. A press on a commit
  unfolds its message and files.
- **Explorer**, which a folder opens on, with every file in git's colours. A
  file shows marks beside the lines that changed, and a press on one opens the
  diff. **Source Control** (⌥⌘G) lists what changed, by folder, and a
  second press goes back to the files.
- **Markdown** as a page beside its text, which follows as you type (⌥⌘V), or
  the page alone (⇧⌘V): tables, code, LaTeX, pictures from the folder, links
  between files and boxes to tick. It is
  [Limark](https://github.com/AlfonsoCampodonico/markdown)'s page.
- **Worktrees and submodules**, also of a bare repository, are listed in Source
  Control with their branches. A press, or *Switch Worktree…*, goes to one, at
  the same file. A worktree's history is in another folder, which the app asks
  you for once, as it can only read what you pick.
- **Go to a file**, **command palette**, **find** in a file and **search** in
  all of them.
- It follows the folder: a file you save elsewhere is compared again.

It does not stage or commit, and has no terminal and no extensions.

## What it may do

A Limen program can do only what it is granted, and macOS's sandbox holds it
to that. This one is granted a window, the folder you pick in the system's
dialog, and the clipboard. It writes there only the files you save or make. It
has no network and starts no other program, `git` included: [git.lmn](git.lmn)
reads `.git` itself and never writes to it, and [diff.lmn](diff.lmn) compares
the files.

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
limen run limen_code.lmn --grant fs=PATH/TO/REPO
```

With `:ro` after the path it can write nothing.

## Keys

| Keys | |
|---|---|
| ⌘P, then a name or `name:line` | go to a file |
| ⇧⌘P | every command, with its keys |
| ⌘F, ⌘G, ⇧⌘G | find, next and previous |
| ⇧⌘F | search in all files |
| ⇧⌘E, ⌥⌘G, ⌥⇧⌘G | explorer, source control, git graph |
| ⌘B | the sidebar |
| F7, ⇧F7 | next and previous change |
| ⌥⌘↓, ⌥⌘↑ | next and previous file |
| ⌥⌘→, ⌥⌘← | next and previous tab |
| ⌘W, ⇧⌘T | close a tab, and open it again |
| ⌘K | keep a tab: the next file opens beside it |
| ⌘D | side by side or one column |
| ⌘E | whole files or only what is near a change |
| ⌘S, ⌥⌘S | save, and save all |
| ⌘Z, ⇧⌘Z | undo and redo |
| ⌘/, ⇧⌘K | comment lines, and delete them |
| ⌥↑, ⌥↓, with ⇧ too | move lines, and copy them |
| ⌥⌘V, ⇧⌘V | Markdown's page beside the text, and alone |
| ⌘N | a new file |
| ⌘+, ⌘−, ⌘0 | text size |

In what is only to read, a commit for one, `n` and `p` go to the next and the
previous change, `]` and `[` to files, and space scrolls.

## What it does not read yet

- Reftable refs and split indexes.
- Filters: with `core.autocrlf` or Git LFS, files can show as changed when git
  says they are not.
- Pictures from the web in Markdown, which show as their description: the app
  has no network.
- Your global gitignore, and changes to a file's mode alone.

## Work on it

| File | |
|---|---|
| `limen_code.lmn` | starts the window and the worker |
| `app.lmn` | what the window shows and what each press does; no I/O |
| `work.lmn` | reads and writes the disk, beside the window |
| `git.lmn`, `ignore.lmn` | repositories |
| `ground.lmn` | the folders that were picked, by their paths |
| `edit.lmn` | what typing does to a text, and undo |
| `find.lmn` | texts in files, and names by a few letters |
| `graph.lmn` | the tree of commits |
| `diff.lmn` | lines and words compared |
| `paint.lmn` | colours for code |
| `doc.lmn`, `draw.lmn` | rows, and how they are drawn |
| `sheet.lmn` | which line of a Markdown file is where on its page |
| `md/`, `page/` | read Markdown and LaTeX, and lay them out; from Limark, with colours for code and pictures of HTML added |

```sh
for f in *.lmn md/*.lmn page/*.lmn; do limen test "$f"; done
limen build probe.lmn -o build/probe && python3 dev/compare.py REPO   # against git itself
sh dev/places.sh /tmp/places   # makes worktrees, submodules and the like to try that on
```

[docs/PLAN.md](docs/PLAN.md) has the design and what comes next.

`shot.lmn` works the app without a window and prints a picture of it.

## Licence

[MIT](LICENSE). The letters are
[JetBrains Mono](https://www.jetbrains.com/lp/mono/), under the
[SIL Open Font License](assets/JetBrainsMono-OFL.txt).
