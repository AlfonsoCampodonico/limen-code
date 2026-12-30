#!/usr/bin/env python3
"""Hold what git.lmn and diff.lmn find against git itself.

    limen build probe.lmn -o build/probe
    python3 dev/compare.py REPO [COMMITS]

Checks the branch, what is staged, changed and ignored, who changed the lines of some files, the files, the worktrees, and for each of the
last COMMITS commits its author, title and files, with their added and
removed lines against `git diff --minimal --numstat`. Files that moved are
reported, not failed: git and this app guess those in their own ways.
"""
import os, re, subprocess, sys

repo, n = os.path.realpath(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "50"
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*a):
    return subprocess.run(["git", "-c", "core.quotepath=off", "-C", repo, *a], capture_output=True, check=True).stdout.decode("utf8", "replace")


def probe(*a):
    r = subprocess.run([here + "/build/probe", "--grant", "fs=/:ro", "--", repo, *a], capture_output=True)
    if r.returncode:
        sys.exit("probe: " + r.stderr.decode() + r.stdout.decode()[-500:])
    return r.stdout.decode("utf8", "replace").splitlines()


bad = 0


def same(what, got, want):
    global bad
    if got != want:
        bad += 1
        print("DIFFERENT", what)
        if isinstance(got, set):
            print("  only here:", sorted(got - want)[:8])
            print("  only git: ", sorted(want - got)[:8])
        else:
            print("  here:", got, "\n  git: ", want)


lines = probe("status")
staged, changed = set(), set()
bare = git("rev-parse", "--is-bare-repository").strip() == "true"
for l in [] if bare else git("status", "--porcelain", "--no-renames", "-uall").splitlines():
    x, y, path = l[0], l[1], l[3:].strip('"')
    if path.endswith("/"):
        continue  # a repository of its own: left out here
    if x == "?":
        changed.add("? " + path)
    elif "U" in (x, y) or x + y in ("AA", "DD"):
        changed.add("U " + path)
    else:
        if x != " ":
            staged.add(x + " " + path)
        if y != " ":
            changed.add(y.replace("T", "M") + " " + path)
if not bare:
    those = git("status", "--porcelain", "--ignored=matching", "-uall", "-z").split("\0")
    same("ignored files", {l[8:] for l in lines if l.startswith("ignored ")}, {l[3:] for l in those if l.startswith("!! ") and not l.endswith(".DS_Store")})
mine = set()
for l in lines:
    if l.startswith("staged "):
        k, was, path = l[7:].split("\t")
        mine |= {"D " + was, "A " + path} if k == "R" else {k + " " + path}
same("staged", mine, staged)
same("changed", {l[8:] for l in lines if l.startswith("changed ")}, changed)
# who changed the lines of some files, as they are on the disk
if not bare and git("rev-list", "-n1", "--all").strip():
    for f in git("ls-files").splitlines()[:: max(1, len(git("ls-files").splitlines()) // 20)]:
        if not os.path.isfile(os.path.join(repo, f)) or os.path.islink(os.path.join(repo, f)):
            continue
        r = subprocess.run(["git", "-C", repo, "blame", "--porcelain", "--", f], capture_output=True)
        if r.returncode:
            continue  # it is not in a commit yet
        want = [m[1].lstrip("0")[:1] and m[1] or "0" for m in re.finditer(r"^([0-9a-f]{40,64}) \d+ \d+", r.stdout.decode("utf8", "replace"), re.M)]
        same("blame of " + f, [l.split()[0] for l in probe("blame", f)], want)
trees = set()
for part in git("worktree", "list", "--porcelain").split("\n\n"):
    has = dict((l.split(" ", 1) + [""])[:2] for l in part.splitlines())
    if has:
        path = has["worktree"]
        if not path.startswith("/"):  # an older git, with a path that a newer one wrote
            path = os.path.realpath(os.path.join(repo, git("rev-parse", "--git-common-dir").strip()) + "/worktrees/x/" + path)
        if "/.git/" in path:  # git says where a submodule's data is
            path = repo
        has["worktree"] = path
        at = "bare" if "bare" in has else has["branch"].removeprefix("refs/heads/") if "branch" in has else has["HEAD"][:7]
        if "bare" in has and os.path.basename(path).startswith("."):
            has["worktree"] = os.path.dirname(path)
        gone = "" if "bare" in has or os.path.exists(has["worktree"] + "/.git") else "gone"
        trees.add(f"worktree {has['worktree']}\t{at}\t{'here' if has['worktree'] == repo else gone}")
same("worktrees", {l for l in lines if l.startswith("worktree ")}, trees)
if not bare:
    modules = {repo + "/" + l.split("\t", 1)[1] for l in git("ls-files", "-s").splitlines() if l.startswith("160000")}
    modules = {m for m in modules if os.path.exists(m + "/.git")}
    same("submodules", {l[7:].split("\t")[0] for l in lines if l.startswith("module ") and not l.endswith("gone")}, modules)
    above = git("rev-parse", "--show-superproject-working-tree").strip()
    same("what it is a submodule of", {l[6:].split("\t")[0] for l in lines if l.startswith("above ")}, {above} - {""})
branch = subprocess.run(["git", "-C", repo, "symbolic-ref", "--short", "-q", "HEAD"], capture_output=True).stdout.decode().strip()
if subprocess.run(["git", "-C", repo, "rev-parse", "-q", "--verify", "HEAD"], capture_output=True).returncode:
    print("no commits yet")
else:
    same("head", lines[0], f"branch {branch} {git('rev-parse', 'HEAD').strip()}")
    commits, now = {}, None
    quiet = {}
    for l in probe("log", n, "--files"):
        if l.startswith("commit "):
            now = l[7:47]
            commits[now] = (l[48:], [])
        else:
            commits[now][1].append(l)
    for l in probe("log", n, "--files", "--quiet"):
        if l.startswith("commit "):
            now = l[7:47]
        elif not l.startswith("R"):
            k, was, path, *c = l.split("\t")
            quiet[now, path] = c
    want = git("log", "--format=%H %at %an: %s", "-n", n).splitlines()
    same("the commits", set(commits), {w[:40] for w in want})
    more = quieter = files = 0
    for w in want:
        if w[:40] not in commits:
            continue
        head, got = commits[w[:40]]
        same(w[:40], head.split(": ")[0], w[41:].split(": ")[0])
        parents = git("rev-list", "--parents", "-n1", w[:40]).split()[1:]
        base = parents[0] if parents else git("hash-object", "-t", "tree", "/dev/null").strip()
        theirs = {}
        for l in git("diff", "--minimal", "--numstat", "--no-renames", "--ignore-submodules=none", base, w[:40]).splitlines():
            a, d, path = l.split("\t")
            theirs[path] = (a, d)
        seen = set()
        for l in got:
            k, was, path, *c = l.split("\t")
            if k == "R":
                seen |= {was, path}
                continue
            files += 1
            c = ("-", "-") if c == ["binary"] else tuple(c)
            seen.add(path)
            g = theirs.get(path)
            if g and g != c and "-" not in g + c:
                # both changes must lead from one text to the other
                if int(c[0]) - int(c[1]) != int(g[0]) - int(g[1]):
                    same(f"{w[:10]} {path}", c, g)
                else:
                    more += int(c[0]) - int(g[0])
        same(w[:10] + " files", seen, set(theirs))
        # and without the changes that are only of spaces
        for l in git("diff", "-w", "--minimal", "--numstat", "--no-renames", "--ignore-submodules=none", base, w[:40]).splitlines():
            a, d, path = l.split("\t")
            c = quiet.get((w[:40], path))
            if c and len(c) == 2 and "-" not in (a, d):
                if int(c[0]) - int(c[1]) != int(a) - int(d):
                    same(f"{w[:10]} {path} without spaces", c, [a, d])
                quieter += int(c[0]) - int(a)
    refs = {}
    for l in git("show-ref", "-d").splitlines():
        at, name = l.split(" ", 1)
        kind = name.split("/")[1]
        if kind in ("heads", "remotes", "tags") and not (kind == "remotes" and name.endswith("/HEAD")):
            refs[name.split("/", 2)[2].removesuffix("^{}")] = at  # a tag's own commit comes after it
    all_ = probe("refs")
    same("branches and tags", {l[4:] for l in all_ if l.startswith("ref ")}, {f"{at} {name}" for name, at in refs.items()})
    tree = {l[7:].strip() for l in all_ if l.startswith("commit ")}
    same("the tree", tree, set(git("rev-list", "--parents", "--branches", "--tags", "--remotes").splitlines()))
    seen = set()
    for l in all_:
        if l.startswith("commit "):
            id_, *parents = l[7:].split()
            seen.add(id_)
            same("a parent before its child " + id_, {p for p in parents if p in seen}, set())
    # where two parted, for branches and tags and commits from all over
    names = [n for n in ("tags/" + l.split("refs/tags/", 1)[1] if "refs/tags/" in l else l.split("/", 2)[2] for l in git("show-ref").splitlines() if re.search(r" refs/(heads|remotes|tags)/", l) and not l.endswith("/HEAD"))]
    some = git("rev-list", "--all").splitlines()
    some = names[:: max(1, len(names) // 20)] + some[:: max(1, len(some) // 20)]
    pairs = [(x, y) for i, x in enumerate(some) for y in some[i + 1 :]]
    pairs = pairs[:: max(1, len(pairs) // 200)]
    for (x, y), at in zip(pairs, probe("bases", *[n for p in pairs for n in p])):
        r = subprocess.run(["git", "-C", repo, "merge-base", "--all", x, y], capture_output=True)
        there = r.stdout.decode().split()
        if at not in (there or [""]):
            same(f"where {x} and {y} parted", at, there)
    print(f"{len(pairs)} pairs of commits")
    print(f"{len(refs)} branches and tags, {len(tree)} commits in the tree")
    print(f"{len(want)} commits, {files} files; {more} more changed lines than git --minimal, {quieter} with -w")
print("FAILED" if bad else "ok")
sys.exit(bool(bad))
