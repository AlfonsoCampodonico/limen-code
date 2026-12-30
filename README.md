# Limen Code

A desktop editor for git repositories, written in
[Limen](https://github.com/AlfonsoCampodonico/limen-lang): fast, simple, and
made for looking at what changed. It has VSCode's layout and keys. macOS on
Apple silicon comes first, and it runs on Linux too.

![A commit side by side, with the words that changed marked](docs/side-by-side.png)

![The same commit in one column, in the dark](docs/one-column-dark.png)

![The git graph, with a commit unfolded](docs/git-graph.png)

- **Diffs** side by side or in one column, with the words that changed marked
  in their lines and code coloured for about 40 kinds of file. All of a
  commit's files are in one scroll, with unchanged lines folded away.
- **Review with the keys**: ⌘] goes to the next change, and on into the next file,
  F7 too, also from the sidebar. ⌘Y stages the one you are at and goes on, *Discard*
  takes it out of the file, which ⌘Z undoes, and after the last one ⇧⌘C goes to the
  message. The status bar says which change it is, of how many.
- **Single lines**: select some lines of a diff, and ⌘Y stages or unstages only
  those. *Discard Selected Lines* takes them out of the file.
- **Compare Branches…** holds two branches, tags or commits against each other: what
  one changed since it parted from the other, as a pull request has it, or all that
  is another between the two. Source Control lists the files, and follows both.
- **File History** lists every commit that changed a file, also under the names it
  had before, and what each did to it.
- **Rendered Manifests…** shows what a change does to Kubernetes: what Helm makes of a
  chart, or Kustomize of a folder, resource by resource, before and after, in your
  working tree, a commit, a comparison or a pull request. A chart is there once more
  for each `values-….yaml` beside it, and *Values Files…* takes in others. It follows as
  you save.
- **Images** show as pictures, and a changed one before and after, side by side.
- **Hide Whitespace Changes**, in the View menu, leaves out what only changed in spaces.
- **Write in a file, also inside its diff**, and see the diff change as you
  type. The old side is only to read. A file that was changed elsewhere
  meanwhile is not written over without asking.
- **Git graph**: every branch, tag and merge as a tree. A press on a commit
  unfolds its message and files. It opens beside the code, and a second press on
  its button goes back.
- **Explorer**, which a folder opens on, with every file in git's colours. A
  file shows marks beside the lines that changed, and a press on one opens the
  diff. What git ignores, as `.env` and build output, is there too, with a faint
  icon, but not in *Go to a file* or the search. A right click renames, moves
  or deletes a file or a folder; what git has no copy of is said before it goes.
  **Source Control** (⌥⌘G) lists what changed, each file with its
  folder, and a second press goes back to the files.
- **Markdown** as a page beside its text, which follows as you type (⌥⌘V), or
  the page alone (⇧⌘V): tables, code, LaTeX, pictures from the folder, links
  between files and boxes to tick. It is
  [Limark](https://github.com/AlfonsoCampodonico/markdown)'s page.
- **LaTeX**, papers and Beamer slides, on the same page as you type, with
  nothing of TeX installed: sections, theorems, formulas and their numbers,
  tables, pictures, footnotes, references, `\input` files, your own commands
  and BibTeX. Slides have their theme's colours, blocks and columns.
- **PDFs** show their pages, drawn by macOS, with the form fields filled in. ← and →
  or a press on the page's number in the status bar go to another page,
  and ⌘+ makes them larger. A PDF that is written again, as LaTeX does, shows again
  at the same place. ⌘F finds text on all pages, also a word that a line's end cut
  in two. A drag selects, two presses take a word and three a line, and ⌘C copies.
- **A changed PDF** has its old pages at the left and the new ones at the right, each
  that differs with a red or a green edge. Those that are the same are folded, until
  a press or *Whole Files*, and the keys for changes go from one to the next.
- **Worktrees and submodules**, also of a bare repository, are listed in Source
  Control with their branches. A press, or *Switch Worktree…*, goes to one, at
  the same file. *New Worktree…* makes one for a branch, beside the main folder,
  and a right click removes one, not without asking when that would lose
  something. A worktree's history is in another folder, which the app asks
  you for once, as it can only read what you pick.
- **Stage, discard and commit**: Source Control has a field for the message and a
  Commit button over the changes, and each file or list has its buttons to stage,
  unstage and discard it while the pointer is there. The button's menu also
  pushes or syncs after the commit, or amends the last one. With nothing to commit
  it syncs or publishes the branch. What git has no copy of is only thrown away
  after a yes.
- **Merge and stash**: Merge Branch… takes another branch into yours, and changes
  can be stashed and brought back, from the ⋯ beside that button or the Git menu.
- **Up to date or not**: beside the branch, at the foot of the sidebar, it says *✓ Up to date*, or how
  many commits only its remote one has (↓) and only yours (↑). To know that, the app has
  git fetch the branch's remote when a folder opens and then every three minutes,
  which changes none of your files or branches. *Not checked* means that the last try
  failed, and a press says why. `git config --global limencode.autofetch false` turns
  it off, and *Fetch* still does it when you ask.
- **Branches**: a press on the branch at the foot of the sidebar (⌥⌘B) goes to another one,
  also one that only a remote has, or makes a new one. The Git menu renames and
  deletes them too. A switch that would lose something names the files and
  changes nothing.
- **Fetch, pull, push** and publish a branch, from the Git menu or a press on the
  arrows beside the branch. When both sides have commits, a pull asks whether to
  merge or to rebase. A rebase, cherry-pick or revert that stopped goes on, or is
  aborted, from there too.
- **As git does it**: your `~/.gitconfig` and global gitignore count, and a commit
  that has hooks or is to be signed is made by git itself, with them.
- **Conflicts side by side**: ours at the left, theirs at the right, and over each
  one *Take ours*, *Take both* and *Take theirs*, which ⌘Z takes back. A file that one
  side deleted is kept or deleted as a whole.
- **Pull requests** from GitHub, in Source Control: your branch's first, then those
  that wait for your review, your own and the others, with their checks. A press
  shows what one says as a page, and its files side by side against the commit
  its branch started from, with what people said under the lines they mean.
  *Create Pull Request…* writes one from your branch's commits or the
  repository's template, and pushes the branch. ⌥⌘M comments on a line: comments
  wait until *Finish Review…* sends them together, with your yes or no. *Reply…*,
  *Merge…*, which asks first, and *Open in New Worktree* are in the Pull Request
  menu too. It takes GitHub's [`gh`](https://cli.github.com), signed in.
- **Who changed each line** (⌥⌘L): beside a file's lines, the commit each came
  with and its date, also while you change them. The bar says what the caret's line
  came with, and a press beside it shows that commit.
- **Agents** (⌥⌘A) lists the sessions of Claude Code, Codex and OpenCode on this
  Mac under the worktree they are in, first where one waits for you, and then
  those of today. A press shows what was said as a page that follows along, with
  each change as a diff, and *Open Changes* goes to all that is changed in the
  folder the agent works in. A notification says when one comes to wait. The folders
  that the sessions are read from are picked once, and kept.
- **The Agent view** (⌘L): Claude Code, Codex or OpenCode beside the code, in the
  folder that is open.
  Type and press ↩, and the answer shows as it comes. Before it changes a file you
  see the change as a diff, and before it runs something, the whole of it: buttons,
  or ↑, ↓ and ↩, have the answers that the agent offers in a terminal, and what
  you type instead goes back to it. A press on a file's name opens it, at what
  changed in it. Over the page are its other sessions, a new one (⌥⌘N) and all that
  is changed. Under the field it is said whether it may edit without asking, which
  ⇧Tab changes too. ⇧↩ begins a line, Esc stops it, and ⌘L puts the view away while
  it goes on working. A session from the list of agents goes on here as well (⌥⌘R).
- **Comment for an Agent…** (⇧⌘M, or the other mouse button on a line of a diff or a
  file): say what is to be done about the line, or about those that are selected, and
  the agent gets it with the file, the lines and their text.
- **Terminals** (⌘J) under the text: your own login shell in the folder that is
  open, as many as you want (⌥⌘J), each with its name in the strip above. Colours,
  full-screen programs, the pointer and 10,000 lines back are there. The strip's
  upper edge is drawn to make them higher. The wheel turns what is
  under the pointer. A folder that you go to leaves them as they are, and they end
  with the app. *Choose Shell…* picks another shell for new ones, such as Nushell,
  also where Homebrew, cargo or Nix put it, and that is kept. With a shell that says
  where it asks for a command (OSC 133), as Nushell does by itself, ⌘↑ and ⌘↓ go
  from command to command and one that failed has a red mark. In Nushell a press
  puts its cursor there.
- **Go to a file**, **command palette**, **find** in a file and **search** in
  all of them.
- **Code intelligence**, from the language servers that other editors use too: *Go to
  Definition* (F12, or ⌘ and a press), also inside a diff and into a library, *Find
  References* (⇧F12), *Show Info* (⌥⌘I), the names in a file (⇧⌘O), names to pick
  from as you type (⌘I asks for them), with their import, and what is wrong underlined
  in the text and counted in the status bar (F8 goes to the next). ⌥⌘[ goes back to
  where you were. It knows Go, Rust, TypeScript and JavaScript, Python, YAML, where a
  Kubernetes manifest is held against Kubernetes' own schema, Helm's templates,
  Terraform, C, shell, PHP and Limen, each once its server is installed. None starts
  in a folder before you said so there.
- **Replace** in a file (⌥⌘F), one by one with ↩ or all of them, or in the whole
  folder from the search: a line, a file, or everything after a question, which
  *Undo Replace in Files* takes back. *Match Case* (⌥⌘C) counts for both.
- **Two files at once** (⌘\): each side has its own tabs, and a click or ⌘1 and ⌘2 go
  from one to the other. *Open to the Side* is in the explorer's menu. The same file
  on both sides is one text, to read at one place and write at another. The line
  between them can be drawn, and both sides are there again the next time.
- **Several cursors**: ⌥ and a click, ⌥⇧⌘↓ for the next line, *Add Cursors to Line
  Ends* for what is selected, and ⇧⌘D and ⇧⌘L for more places with the same text.
  All that typing does happens at each of them and is undone in one step. What was
  copied at several is pasted each to its own.
- **Long lines** go on in the next row with *Wrap Long Lines* (⌥⌘Z), in a diff too.
- **Settings…** (⌘,): one of five themes, each light and dark as the system is, any
  fixed-width font you have, the text's size, how diffs show, and keys of your own
  for every command. They are in a file that you can also write yourself, see
  [Settings](#settings).
- **It starts where you left it**: the last folder, its worktree, and the files that
  were open, each at its line.
- It follows the folder: a file that is made, saved or deleted elsewhere shows within
  seconds, also in a folder without git.

It has no extensions.

## What it may do

A Limen program can do only what it is granted, and macOS's sandbox holds it
to that. This one is granted a window, the folders you pick in the system's
dialog, then and in later runs, and the clipboard. It writes there only the files you save, make or
discard, rename, delete or replace in, the worktrees you ask for, and in `.git` only
what these and staging and committing need, and which files were open. It has no network and can start no other program:
[git.lmn](git.lmn) reads `.git` itself, [record.lmn](record.lmn) and
[write.lmn](write.lmn) write to it, and [diff.lmn](diff.lmn) compares the files.

They take git's own locks and move whole files into place, so git can be at
work in the repository too. `dev/compare_writes.py` does the same random
changes with git and with this app, and holds the results against each other.

What takes another program is started by a second one beside the window,
[runner.lmn](runner.lmn). It is not held by the sandbox, as what it starts needs
your files, your settings and the network. What holds it is a short list. It can
start `git`, `gh`, `claude`, `codex`, `opencode`, what shows a notification, and
[a script](dev/app/render) that renders with `helm`, `kustomize` or `kubectl kustomize`, and
nothing else of its own accord, and the window can ask only for what [gitwork.lmn](gitwork.lmn),
[hubwork.lmn](hubwork.lmn), [renderwork.lmn](renderwork.lmn), [cluework.lmn](cluework.lmn) and
[chatwork.lmn](chatwork.lmn) know, not for a command.
A terminal is the exception: the shell in it is started when you open one, runs
as you, and can do all that you can. The window sends it what you type and paste
and what programs in it ask of any terminal, without asking you first.
The shell you choose has to be one that the second program finds itself, and is
kept in `~/Library/Application Support/Limen Code/shell`.
Helm and Kustomize are started only when you open what they render, and again when
files change while that tab is open. They ask no cluster. What a commit has is laid
out in a folder for the while, so nothing of yours is written to. Charts that a
commit's chart depends on are taken from its `charts` folder on your disk while they
are the same, and else fetched by `helm dependency build`. A kustomization that names
something on the web has Kustomize fetch it.
A language server is started by [another script](dev/app/speak), which knows them by
name, in a folder that you said yes to, and ends with the app or when you go to
another folder. It can do all that you can: some run code of the folder, as build
scripts, or fetch what they need, as the YAML one does with schemas. That is why each folder is
asked about, a worktree too, and *Code Intelligence* in the View menu turns it off
again. The folders are kept beside the shell's choice, in `servers`. Of files outside
the folder the window sees only those that a server named.
GitHub is asked by `gh`, with the sign-in it has: the app never sees a token. It
is asked only while the list or a pull request shows, and then once a minute, and
told only what you send: a new pull request, a reply, a review or a merge.
A branch is pushed for it as it is, never by force. Comments that you have not sent
are kept in `.git/limen-code`, and nowhere else.

Of an agent the window reads the files of its sessions, and nothing before you pick
the folder they are in: `~/.claude`, `~/.codex` or `~/.local/share/opencode`
(⇧⌘. shows such folders in the dialog). It sends them nowhere, and writes
nothing there. macOS's record of picked folders lets it read them again at the next
start. The app can also be built to have them without a pick, only to read:

```sh
AGENTS=1 sh dev/mac_app.sh
```

It can't see which programs run. Claude Code writes down which of its sessions
are open and busy. Codex and OpenCode do not, so a turn of theirs that has not
ended counts as at work until it was quiet for ten minutes, and as waiting for
you for an hour. What Codex does within the ChatGPT app is listed too, where that
keeps it in `~/.codex`; chats with ChatGPT are not on the disk to be read.

Claude Code in the window is the `claude` that your shell finds, with your
account, settings, hooks and permissions, talked with through a pipe as an editor
does. It starts with the first thing you say. In a folder that Claude Code was
never told to trust the app asks first, as that way of starting it does not. It
ends with *End Session* or with the app, after the turn it is in. A
session that is open in a terminal stays there as it is, and a copy of it goes on
in the window. Pictures and slash commands that need a terminal's screen do not
work there: the terminal has all of Claude Code.

Codex is started as `codex app-server` and OpenCode as `opencode acp`, which is how
editors talk with them too, with their own settings and sign-in. Until you pick
another way under the field, those settings say what each may do without asking.
OpenCode by itself changes files and runs commands without a question. Codex only
reads in a folder that it was never told to trust. They do not say whether a window
of theirs has a session open: such a window does not show what is said here.

## Build it

On a Mac with Apple's command line tools (`xcode-select --install`):

```sh
brew install AlfonsoCampodonico/limen/limen   # 0.9.30 or later; `brew upgrade limen`
sh dev/mac_app.sh        # makes build/Limen Code.app
open "build/Limen Code.app"
```

The app is signed for the Mac that built it, not notarised.

On Linux, with a C compiler, the headers of GTK 4.10 or later
(`libgtk-4-dev` on Debian and Ubuntu) and a Wayland session:

```sh
sh dev/linux_app.sh      # makes build/linux/usr
build/linux/usr/bin/limen-code
```

[dev/release](dev/release/README.md) makes what others can install.

To start it on a repository from a terminal:

```sh
limen run limen_code.lmn --grant fs=PATH/TO/REPO
```

With `:ro` after the path it can write nothing.

## Keys

On Linux Ctrl is ⌘, Alt is ⌥ and Shift is ⇧. In a terminal there, keys with Ctrl
are the shell's, but for Ctrl+V, which pastes, Ctrl+C while something is selected,
which copies it, and Ctrl+J, which goes back to the code.
This takes a Limen after 0.9.30: with that one no key with Ctrl reaches a terminal,
and code is in the desktop's font, whose words can overlap.

| Keys | |
|---|---|
| ⌘P, then a name or `name:line` | go to a file |
| ⇧⌘P | every command, with its keys |
| ⌘F, ⌘G, ⇧⌘G | find, next and previous |
| ⌥⌘F, ⌥⌘C | replace; large and small letters count |
| ⇧⌘F | search in all files |
| ⇧⌘E, ⌥⌘G, ⌥⌘A, ⌥⇧⌘G | explorer, source control, agents, git graph |
| ⌥⌘W, ⌥⌘R | the next agent that waits; go on with the session in sight |
| ⇧⌘M | a comment for an agent on the line, or on what is selected |
| ⌘L, ⌥⌘N | the Agent view, and away; a new session in it |
| ⌘J, ⌥⌘J | the terminals, and back; another one |
| ⇧PgUp, ⇧PgDn | read back in a terminal |
| ⌘↑, ⌘↓ | the command before, the next one, in a terminal |
| ⌘B | the sidebar |
| ⌘], ⌘[ or F7, ⇧F7 | next and previous change, also in other files |
| ⌘Y | stage the change you are at, or the lines that are selected, and go to the next; unstage it in what is staged |
| ⌥⌘↓, ⌥⌘↑ | next and previous file |
| ⌥⌘→, ⌥⌘← | next and previous tab |
| ⌘W, ⇧⌘T | close a tab, and open it again |
| ⌘K | keep a tab: the next file opens beside it |
| ⌘D | side by side or one column |
| ⌘\ | two sides: the file on another one too, or more of them there |
| ⌘1, ⌘2 | the left side, and the right one |
| ⌥⇧⌘→, ⌥⇧⌘← | move the tab to the other side |
| ⌥⌘Z | wrap long lines |
| ⌘E | whole files or only what is near a change |
| ⌥⌘K, ⌥⇧⌘K | stage a file, and unstage it |
| ⇧⌘C | write the message for a commit |
| ⌘⏎ | commit, with what is typed over the changes |
| ⌥⌘B | go to another branch, or make one |
| ⌘S, ⌥⌘S | save, and save all |
| ⌘Z, ⇧⌘Z | undo and redo |
| ⌥ and a click | one more cursor, or one less |
| ⇧⌘D, ⇧⌘L | select the next place with the same text too, and all of them |
| ⌥⇧⌘↑, ⌥⇧⌘↓ | one more cursor, on the line above and below |
| Esc | back to one cursor |
| ⌘/, ⇧⌘K | comment lines, and delete them |
| ⌥↑, ⌥↓, with ⇧ too | move lines, and copy them |
| ⌥⌘V, ⇧⌘V | the page of Markdown or LaTeX beside the text, and alone |
| ⌘N | a new file |
| ⌘+, ⌘−, ⌘0 | text size |

Most of them can be others: see [Settings](#settings). The Settings window lists each
command with the keys it has now, and so does ⇧⌘P.

In what is only to read, a commit for one, `n` and `p` go to the next and the
previous change, `]` and `[` to files, and space scrolls.

## Settings

⌘, opens them, and what you change there holds at once. They are kept in
`~/Library/Application Support/Limen Code/settings.json`, and on Linux in
`~/.config/limen-code/settings.json`:

```json
{
  "theme": "Gruvbox",
  "font": "Menlo",
  "textSize": 13,
  "sideBySide": true,
  "wholeFiles": false,
  "hideWhitespaceChanges": false,
  "wrapLongLines": true,
  "notifyWhenAgentWaits": true,
  "keys": {
    "Save All": "cmd+shift+S",
    "Git Graph": "F6",
    "Delete Line": ""
  }
}
```

The themes are Limen, GitHub, One, Solarized and Gruvbox. Without a `font` it is
JetBrains Mono, which the app brings. `keys` has commands by their names in the menus,
with `cmd` (`ctrl` on Linux), which may have `alt` and `shift` beside it, and a letter,
digit, sign or arrow, or with one of F1 to F12. `""` takes a command's keys away, and
keys that you give to one command are no longer another's. The app reads the file when
it starts and when Settings opens. One that is broken is said and left as it is.
`start.json` beside it is the app's own, so that its window opens as it was.

On Linux another font shows from the next start on, and takes a Limen after 0.9.30.

## What it does not do yet

- A deleted file does not go to the Trash. A folder that has a repository in it
  is not deleted, nor renamed when that is a worktree or a submodule.
- A folder without git opens again, but not the files that were open in it.
- Reftable refs and split indexes.
- Filters: with `core.autocrlf` or Git LFS, files can show as changed when git
  says they are not.
- Pictures from the web in Markdown, which show as their description: the app
  has no network.
- A PDF's links do nothing. One that is encrypted, also without a password, is
  coarse or does not open, and its text can't be read. On Linux nothing draws the
  pages, though their text is found and copied.
- The text of a PDF is what its fonts say: a scan has none, unless a program that
  reads scans put it there, and some old fonts, or those of Chinese, Japanese and
  Korean that are not in the file, do not say it. Text goes in the order in which it
  was drawn, and Arabic and Hebrew can come out backwards.
- What differs within a page of a PDF is not marked, only that something does. It goes by
  what the page draws with, not by how it looks: a program that numbers its letters
  anew can make a page count as changed that looks the same, and a font that alone
  changed is not seen. Of all files at once, a PDF still shows only its size.
- What a chart makes up anew each time, as `randAlphaNum` or `now` do, shows as
  changed. A chart is rendered without a cluster, so `lookup` finds nothing, and
  plugins of Kustomize and its charts of Helm are not started.
- An image shows only its first frame, and SVG shows as text.
- LaTeX is read by the app itself, not by TeX: it looks like the document, but
  lines and pages end elsewhere, and the letters are the system's. TikZ and
  other drawings show as their name, what packages define is unknown unless it
  is common, and a slide shows its last step.

## What it leaves to git

- Hooks, signing, settings outside the repository, and all that goes over the
  network: the second program has `git` do it. A password or passphrase has to come
  from a helper with its own window or from an agent, or the command be run in a
  terminal. Without the second program, as in `limen run`, only the repository's own
  settings count, and it asks before it commits past a hook or without a signature.
- Switch branches where a hook is to run after it, where files go through a
  filter or a change of line ends, or where only some files are checked out: the
  second program has `git` do it.
- Run filters: files under Git LFS are refused.
- Discard a change to a submodule.
- Make a worktree of a commit with files under filters, or remove one that is
  locked, has submodules checked out, or is at a commit that no branch has.

## Work on it

| File | |
|---|---|
| `limen_code.lmn` | starts the window and the worker |
| `app.lmn` | what the window shows and what each press does; no I/O |
| `work.lmn` | reads and writes the disk, beside the window |
| `git.lmn`, `ignore.lmn` | reads repositories |
| `record.lmn` | stages, discards and commits |
| `write.lmn` | writes objects, the index and branches; shared with [limen-git](https://github.com/AlfonsoCampodonico/limen-git) |
| `turn.lmn` | takes the files from one commit to another; shared too |
| `agents.lmn` | the sessions of agents, and what was said in them |
| `errands.lmn`, `runner.lmn` | have other programs started, and start them; `dev/app` has the scripts that join the two |
| `termwork.lmn`, `seat.lmn` | make a terminal, and put the shell in it |
| `shells.lmn` | which shells there are, and the one that was chosen |
| `settings.lmn`, `themes.lmn` | what the user can set, as it is written down, and the colours |
| `keeper.lmn`, `faces.lmn` | keep that in the user's files, and find the fonts there are |
| `signs.lmn` | keys in the window's texts, as the system writes them |
| `term.lmn` | what the bytes that programs write make of a screen |
| `shell.lmn` | a terminal as it is shown |
| `chat.lmn` | a session of an agent in the window: what it says, asks and is told |
| `peer.lmn` | the protocols of Codex and OpenCode |
| `chatwork.lmn` | starts an agent and passes lines on, beside the window |
| `sqlite.lmn` | reads a SQLite database, which is where OpenCode keeps them |
| `ground.lmn` | the folders that were picked, by their paths |
| `torn.lmn` | files with the marks of conflicts |
| `gitwork.lmn` | what git itself does for the app |
| `whose.lmn`, `blame.lmn`, `lines.lmn` | who last changed each line, as `git blame` finds it |
| `versus.lmn`, `trace.lmn` | two branches held against each other, and the commits that changed a file |
| `rendered.lmn`, `renderwork.lmn` | what Helm and Kustomize make, resource by resource, and has them make it |
| `hubwork.lmn`, `pulls.lmn` | what `gh` does for it, and pull requests as they are shown |
| `edit.lmn` | what typing does to a text, and undo |
| `find.lmn` | texts in files, and names by a few letters |
| `graph.lmn` | the tree of commits |
| `diff.lmn` | lines and words compared |
| `paint.lmn` | colours for code |
| `doc.lmn`, `draw.lmn` | rows, and how they are drawn |
| `pdf.lmn` | finds a PDF's pages, and makes of one a file that the platform draws |
| `letters.lmn` | the text of a PDF's page, and where each letter of it is |
| `book.lmn` | what is shown as pages: a PDF, or an image |
| `shelf.lmn` | the pages of a PDF or the sides of an image, and which to draw |
| `sheet.lmn` | which line of a Markdown or LaTeX file is where on its page |
| `tex/` | reads LaTeX documents, Beamer's slides and BibTeX |
| `md/`, `page/` | read Markdown and formulas, and lay out pages; from Limark, with colours for code and pictures of HTML added |

```sh
for f in *.lmn md/*.lmn page/*.lmn tex/*.lmn; do limen test "$f"; done
limen build probe.lmn -o build/probe && python3 dev/compare.py REPO   # against git itself
python3 dev/compare_writes.py   # the same for what it writes, in repositories it makes up
limen build leaves.lmn -o build/leaves && python3 dev/compare_pdf.py FILE.pdf   # its pages against poppler's
limen build texts.lmn -o build/texts && python3 dev/compare_text.py FILE.pdf   # and its text
python3 dev/agents.py   # makes the databases in test/ again
sh dev/places.sh /tmp/places   # makes worktrees, submodules and the like to try that on
```

[docs/PLAN.md](docs/PLAN.md) has the design and what comes next.

`shot.lmn` works the app without a window and prints a picture of it.

## Licence

[MIT](LICENSE). The letters are
[JetBrains Mono](https://www.jetbrains.com/lp/mono/), under the
[SIL Open Font License](assets/JetBrainsMono-OFL.txt).
