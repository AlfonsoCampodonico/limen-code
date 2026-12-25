# Plan

An app to look at diffs in: fast, good and simple, in Limen from the window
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
- **Read only.** The first version has no way to write.
- **Myers' algorithm** in linear space, after lines found on one side only are
  set aside, with a limit on how long it looks for the shortest answer. Changes
  then slide to where a reader expects them, and lines of a change are paired
  by likeness to find the words that differ.

## Done

1. Diffs of lines and words.
2. Repositories: loose objects, packs, the index, ignore rules, renames.
3. Colours for code.
4. The window: changes, history, files, tabs, search, selection, both layouts.

## Next

1. Find text in a diff.
2. Compare two branches or commits.
3. Linked worktrees and submodules.
4. A history of one file, and blame.
5. A notarised download, and Linux, where Limen's `ui` uses GTK 4.
6. Editing, if reading alone turns out not to be enough.
