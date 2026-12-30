# Plan

An editor to look at diffs in: fast, good and simple, in Limen from the window
to the reader of `.git`.

## Decisions

- **Native window, drawn diff.** The sidebar, tabs, menus and toolbar are the
  system's, through Limen's `ui` module. The diff is one canvas: only the rows
  near the window are drawn, in pictures of 32 rows that the system keeps, so
  that scrolling moves pictures and does not draw.
- **It never starts `git`.** With no `exec` grant the app can hold a folder
  picked by the user and nothing else. `dev/compare.py` holds its reader
  against the real git.
- **The window never waits.** `app.lmn` is a pure function from what happened
  to a new state and a list of things to ask for. `work.lmn` answers from
  another task.
- **One text for a file.** What is typed goes to a draft by the file's path,
  and every tab that shows the file shows the draft, a diff too: it is compared
  again at each key, which takes 7 ms for 10,000 lines. Only saving writes, and
  only if the disk still has what was read.
- **Git can be at work too.** `.git` is written under git's own locks, and each
  file is moved into place whole. What git would run or knows from elsewhere,
  as hooks and signing, is looked for and asked about, not passed over.
- **Agents are read from their files**, as `.git` is: no network and no program
  asked. Only the folders that were picked.
- **Other programs are started beside the window**, by one that knows a short
  list of what to do. Limen lets no program both start others and have the
  folders its user picks, and what it starts would be held to its sandbox. Two
  pipes join them, so neither needs the network or a file.
- **Claude Code is talked with in its own JSON lines** (`--input-format
  stream-json`), and the window makes the page of them. What it asks to do is
  shown whole before it can be allowed, no answer is chosen beforehand, and only
  the lasting permissions that Claude Code offers are offered.
- **A terminal's bytes cross to the window** as they are, and the window makes
  the screen of them. The runner only holds the pseudo-terminal, which takes C:
  Limen has none of its own. The user chose that a shell starts without asking.
- **A commit is rendered in a repository of its own**, which borrows the objects of
  the user's: only the folder, and what its files name outside it, is checked out
  there, so nothing is written to the user's files, index or worktree list. What a
  commit renders to is kept until the window closes.
- **Rendered text is compared by resource**, its kind, namespace and name, as Helm
  and Kustomize put them in another order when one is added. The letters at the end
  of a ConfigMap's name that say what is in it are left out of that.
- **Language servers know the code**, and the app does not try to: `clue.lmn` is
  what an editor says to one and makes of its answers, `cluework.lmn` starts it
  beside the window. They are told the text as it is in the window, saved or not, of
  the files that are shown, so a diff's new side has all of it. An answer that comes
  once the caret is elsewhere is dropped. There is no renaming, no formatting and
  nothing under a resting pointer: a canvas hears of the pointer only while it is
  pressed.
- **A folder is trusted by its path** for that, not its repository, so that the
  worktree of somebody's pull request is asked about anew.
- **Nushell starts through another shell**, `zsh -l -c` for most, as it reads none
  of the files that say where Homebrew's programs are. `$SHELL` stays the user's
  own, for programs that give it a line of `sh`.
- **A terminal's keys go through a field out of sight**, as `ui` tells a canvas of
  no key with Control, but gives a field's `takes` to the program.
- **VSCode's layout and keys**, where a Mac's menus can have them.
- **Myers' algorithm** in linear space, after lines found on one side only are
  set aside, with a limit on how long it looks for the shortest answer. Changes
  then slide to where a reader expects them, and lines of a change are paired
  by likeness to find the words that differ.

## Done

1. Diffs of lines and words.
2. Repositories: loose objects, packs, the index, ignore rules, renames.
3. Colours for code.
4. The window: tabs, sidebar, selection, both layouts.
5. VSCode's explorer, search, source control, quick open, palette and find.
6. Editing and saving, also inside a diff.
7. The tree of commits.
8. Markdown as a page.
9. Worktrees, submodules, bare repositories and borrowed objects.
10. Staging, discarding and committing.
11. Making and removing worktrees.
12. The agents at work on this computer, by worktree, with a notification when
    one waits.
13. Conflicts side by side.
14. The user's own settings, hooks, signing, fetch, pull and push, through git.
15. Making, switching, renaming and deleting branches.
16. Pull requests, through `gh`: reading, making, reviewing and merging them.
17. Who last changed each line of a file.
18. Terminals: the user's own shell under the text.
19. Sessions of Claude Code, Codex and OpenCode in a view beside the code, with
    what they ask, and comments on lines of the code for them.
20. LaTeX and Beamer as a page, read by the app itself.
21. PDFs, page by page as macOS draws them, and the old pages beside the new.
22. Nushell, or another shell, in the terminals.
23. The last folder and its files at the start, renaming and deleting, ignored files.
24. Replacing in a file and in all of them, and long lines in several rows.
25. Two branches or commits held against each other, and the history of one file.
26. Staging single lines, and leaving out changes of nothing but spaces.
27. Images, before and after.
28. What Helm and Kustomize make of a change, resource by resource.
29. Settings: themes, the font and size of code, and keys of the user's own.
30. Two sides with tabs of their own, and several cursors.
31. Definitions, references, names as one types and what is wrong, through language
    servers.
32. The text of PDFs, found, selected and copied.

## Next

1. A first release of the packages that `dev/release` makes: a notarised image,
   Homebrew, and Linux, where Limen's `ui` uses GTK 4 and draws no PDFs yet.
