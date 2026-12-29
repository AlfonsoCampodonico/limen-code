#!/usr/bin/env python3
"""Hold what record.lmn writes against git itself.

    limen build probe.lmn -o build/probe
    python3 dev/compare_writes.py [SEEDS] [sha256]

Makes repositories in a temporary folder, two of each alike, and changes files
in both the same way. In one git stages, unstages, throws away and commits, in
the other this app does. After each step the index, the files, the status and
the last commit must be the same, and `git fsck` must find nothing wrong.
"""
import os, random, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 16
kind = "sha256" if "sha256" in sys.argv else "sha1"
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
top = os.path.realpath(tempfile.mkdtemp(prefix="limen-code-writes-"))
PROBE = os.environ.get("PROBE", here + "/build/probe")
GIT = os.environ.get("GIT", "/usr/bin/git")
env = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}


def git(repo, *a, ok=True):
    r = subprocess.run([GIT, "-c", "core.quotepath=off", "-C", repo, *a], capture_output=True, env=env)
    if ok and r.returncode:
        raise Exception(f"git {a}: {r.stderr.decode()}")
    return r.stdout.decode("utf8", "surrogateescape")


def app(repo, *a, ok=True):
    r = subprocess.run([PROBE, "--grant", "fs=/", "--", repo, *a], capture_output=True)
    if ok and r.returncode:
        raise Exception(f"app {a}: {r.stderr.decode()}")
    return r.stdout.decode() + ("" if ok else r.stderr.decode())


def files(repo):
    out = {}
    for d, folders, names in os.walk(repo):
        if ".git" in folders:
            folders.remove(".git")
        for n in names + [f for f in folders if os.path.islink(os.path.join(d, f))]:
            p = os.path.join(d, n)
            if n == ".git":
                continue
            out[os.path.relpath(p, repo)] = os.readlink(p) if os.path.islink(p) else (open(p, "rb").read(), os.stat(p).st_mode & 0o111 != 0)
    return out


def state(repo):
    git(repo, "fsck", "--strict", "--no-dangling")
    commit = git(repo, "log", "-1", "--format=%T %an %ae %s%n%b", ok=False)
    return {
        "index": git(repo, "ls-files", "-s"),
        "status": git(repo, "status", "--porcelain=v1", "-uall", "--no-renames"),
        "commit": commit,
        "commits": git(repo, "rev-list", "--count", "HEAD", ok=False),
        "files": files(repo),
        "branches": git(repo, "for-each-ref", "--format=%(refname) %(tree) %(HEAD) %(upstream)"),
        "locks": [f for f in os.listdir(git(repo, "rev-parse", "--absolute-git-dir").strip()) if f.endswith(".lock")],
        "history": [l.split("\t")[-1] for l in git(repo, "reflog", "--format=x%x09%gs", ok=False).splitlines() if "\treset:" not in l],
    }


NAMES = ["a", "a.txt", "a/b", "b/c.txt", "b/c/d", "b.x", "ü/ñ o.txt", "z/deep/er/file", "run.sh", "crlf.txt", "bin.png", "a-b"]


def shake(r, repos):
    """Changes some files, the same way in each."""
    for _ in range(r.randint(1, 5)):
        name, what = r.choice(NAMES), r.random()
        text = bytes(r.choices(b"abc \n\r\0\xff", k=3)) if name == "bin.png" else "".join(f"line {r.randint(0, 9)}\n" for _ in range(r.randint(0, 30))).encode()
        if name == "crlf.txt":
            text = text.replace(b"\n", b"\r\n")
        to = r.choice(["a.txt", "nowhere", "b"])
        can_run = r.random() < 0.3
        for repo in repos:
            p = os.path.join(repo, name)
            if what < 0.2:
                if os.path.isdir(p) and not os.path.islink(p):
                    shutil.rmtree(p)
                elif os.path.lexists(p):
                    os.remove(p)
                continue
            # what is in its way
            up = repo
            for part in name.split("/")[:-1]:
                up = os.path.join(up, part)
                if os.path.lexists(up) and (os.path.islink(up) or not os.path.isdir(up)):
                    os.remove(up)
                os.makedirs(up, exist_ok=True)
            if os.path.islink(p):
                os.remove(p)
            elif os.path.isdir(p):
                shutil.rmtree(p)
            if what < 0.28:
                if os.path.lexists(p):
                    os.remove(p)
                os.symlink(to, p)
            else:
                open(p, "wb").write(text)
                os.chmod(p, 0o755 if can_run else 0o644)


def run(seed):
    r = random.Random(seed)
    one, two = f"{top}/{seed}-git", f"{top}/{seed}-app"
    for repo in (one, two):
        subprocess.run([GIT, "init", "-q", "-b", "main", "--object-format=" + kind, repo], check=True, env=env)
        for k, v in [("user.name", "Ada L"), ("user.email", "ada@example.com")] + ([("index.version", "4")] if seed % 3 == 0 else []):
            git(repo, "config", k, v)
        open(repo + ("/.gitattributes" if seed % 4 else "/.git/info/attributes"), "w").write("*.txt text=auto\n")
        if seed % 4:
            open(repo + "/run.sh", "w").write("#!/bin/sh\n")
            os.chmod(repo + "/run.sh", 0o755)
            git(repo, "add", ".")
            git(repo, "commit", "-qm", "first")
    log, count = [], 0
    for step in range(12):
        if r.random() < 0.8:
            shake(r, (one, two))
        what = r.choice(["stage", "stage", "stage all", "parts", "parts out", "unstage", "unstage all", "restore", "commit", "commit all", "amend", "branch", "switch", "switch", "switch", "rename", "drop", "git gc"])
        changed = [l[3:].strip('"') for l in git(two, "status", "--porcelain=v1", "-uall", "--no-renames", "-z").split("\0") if l[1:2].strip()]
        staged = [l for l in git(two, "diff", "--cached", "--name-only", "--no-renames", "-z").split("\0") if l]
        some = r.sample(changed, r.randint(1, len(changed))) if changed else []
        born = git(one, "rev-parse", "-q", "--verify", "HEAD", ok=False) != ""
        log.append(what)
        message = f"  \nStep {step}  \n\n\n\nWhy.\n\n"
        if what == "stage" and some:
            log.append(some)
            for p in some:
                over = p.split("/")
                hidden = [n for n in range(1, len(over)) if os.path.islink(os.path.join(one, *over[:n]))]
                # one that is gone is only itself, though a folder has its name
                if hidden or not os.path.lexists(f"{one}/{p}") or os.path.isdir(f"{one}/{p}") and not os.path.islink(f"{one}/{p}"):
                    git(one, "rm", "-q", "--cached", "--ignore-unmatch", "--", ":(literal)" + p)
            for p in some:
                if os.path.isfile(f"{one}/{p}") or os.path.islink(f"{one}/{p}"):
                    git(one, "update-index", "--add", "--replace", "--", p, ok=False)
            app(two, "stage", *some)
        elif what in ("parts", "parts out"):
            # change after change must come to what git makes of the whole
            out = what == "parts out"
            only = [l for l in git(two, "diff", *(["--cached"] if out else []), "--name-only", "--no-renames", "--diff-filter=M", "-z").split("\0") if l and not os.path.islink(os.path.join(two, l)) and l != "bin.png"]
            only = [l for l in only if len(git(two, "diff", *(["--cached"] if out else []), "--raw", "--", l).split()) and "old mode" not in git(two, "diff", *(["--cached"] if out else []), "--", l) and "120000" not in git(two, "diff", *(["--cached"] if out else []), "--raw", "--", l)]
            if not only:
                continue
            name = r.choice(only)
            left = 1
            for n in range(400):
                left = int(app(two, "part", name, str(r.randint(0, 9)), *(["--staged"] if out else [])).split()[0])
                if not left:
                    break
            git(one, *(["reset", "-q", "--", name] if out else ["add", "--", name]))
        elif what == "stage all":
            git(one, "add", "-A")
            app(two, "stage")
        elif what.startswith("unstage") and staged:
            # the app's own list has files that moved as one, so all or nothing
            if born:
                git(one, "reset", "-q")
            else:
                git(one, "rm", "-rfq", "--cached", ".")
            app(two, "unstage")
        elif what == "restore" and changed:
            # new files are deleted
            said = app(two, "restore", ok=False)
            log.append(said)
            left = {l[3:] for l in git(two, "status", "--porcelain=v1", "-uall", "--no-renames", "-z").split("\0") if l[1:2].strip()}
            if left and "Left as it is" not in said:
                return seed, log, "not restored", left, said
            for p in [c for c in changed if c not in left]:
                known = git(one, "ls-files", "--", ":(literal)" + p)
                if known:
                    git(one, "checkout", "-q", "--", ":(literal)" + p)
                elif os.path.lexists(f"{one}/{p}"):
                    os.remove(f"{one}/{p}")
        elif what.startswith("commit") or what == "amend" and born:
            if what == "commit all":
                git(one, "add", "-A")
            extra = ["--amend"] if what == "amend" else []
            did = subprocess.run([GIT, "-C", one, "commit", "-q", "-m", message, *extra], capture_output=True, env=env)
            said = app(two, "commit", message, *(["--all"] if what == "commit all" else []), *extra, ok=False)
            if (did.returncode == 0) != said.startswith("made"):
                if not (what == "amend" and b"would make" in did.stderr + did.stdout):
                    return seed, log, "committed by one", did, said
                return seed, [], None, None, count
        elif what in ("branch", "switch", "rename", "drop") and born:
            names = git(one, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()
            here = git(one, "branch", "--show-current").strip()
            to = r.choice([n for n in names if n != here] or [here])
            new = r.choice(["topic", "x/one", "x/two", "x", "ü-1"])
            theirs, ours = {
                "branch": (["switch", "-q", "-c", new], ["switch", new, "HEAD"]),
                "switch": (["switch", "-q", to], ["switch", to]),
                "rename": (["branch", "-m", here, new], ["rename", here, new]),
                "drop": (["branch", "-q", "-d", to], ["drop-branch", to]),
            }[what]
            log.append(theirs)
            if what == "switch" and to == here or what == "rename" and new == here:
                continue
            did = subprocess.run([GIT, "-C", one, *theirs], capture_output=True, env=env)
            said = app(two, *ours, ok=False)
            went = said in ("moved\n", "only 0\n", "")
            if (did.returncode == 0) != went:
                return seed, log, "done by one", did, said
        elif what == "git gc":
            git(one, "gc", "-q")
            git(two, "gc", "-q")
        a, b = state(one), state(two)
        count += 1
        for k in a:
            if a[k] != b[k]:
                return seed, log, k, a[k], b[k]
    return seed, log, None, None, count


def hard():
    """What is refused, asked about, or special; all in one repository and those made of it."""
    repo = top + "/hard"
    failed = []

    def want(what, ok):
        if not ok:
            failed.append(what)

    def put(at, name, text):
        os.makedirs(os.path.dirname(f"{at}/{name}"), exist_ok=True)
        open(f"{at}/{name}", "w").write(text)

    def order(at, *a):
        return app(at, "commit", *a, ok=False)

    subprocess.run([GIT, "init", "-q", "-b", "main", "--object-format=" + kind, repo], check=True, env=env)
    put(repo, "a.txt", "one\n")
    want("nobody", order(repo, "x", "--all") == "nameless\n")
    want("nothing amended", "no commit to amend" in order(repo, "x", "--amend"))
    want("who", order(repo, "one", "--all", "--who=Ada L <ada@example.com>").startswith("made"))
    want("who it was", git(repo, "log", "--format=%an %ae %cn").strip() == "Ada L ada@example.com Ada L")
    put(repo, "a.txt", "two\n")
    want("the same one again", order(repo, "two", "--all").startswith("made"))
    want("nothing staged", "nothing is staged" in order(repo, "three", "--all"))
    want("no message", "needs a message" in order(repo, " \n"))
    # a conflict, and the merge it is of
    for k, v in [("user.name", "Ada L"), ("user.email", "ada@example.com")]:
        git(repo, "config", k, v)
    git(repo, "checkout", "-qb", "side", "HEAD~1")
    put(repo, "a.txt", "other\n")
    put(repo, "side.txt", "x\n")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "side")
    git(repo, "checkout", "-q", "main")
    git(repo, "merge", "side", ok=False)
    want("conflict committed", "conflicts" in order(repo, "merged"))
    want("marks staged", "marks of a conflict" in app(repo, "stage", "a.txt", ok=False))
    want("conflict thrown away", "conflict" in app(repo, "restore", ok=False))
    want("merge amended", "merge" in order(repo, "x", "--amend"))
    # one side of a file as a whole, as git has it
    def again():
        git(repo, "reset", "-q", "--hard")
        git(repo, "merge", "side", ok=False)

    for side in ["ours", "theirs"]:
        app(repo, "keep", "a.txt", side)
        kept = (open(repo + "/a.txt").read(), git(repo, "ls-files", "-s"), git(repo, "status", "--porcelain"))
        again()
        git(repo, "checkout", "-q", "--" + side, "--", "a.txt")
        git(repo, "add", "a.txt")
        want("kept " + side, kept == (open(repo + "/a.txt").read(), git(repo, "ls-files", "-s"), git(repo, "status", "--porcelain")))
        again()
    want("nothing to keep", "no conflict" in app(repo, "keep", "side.txt", "ours", ok=False))
    put(repo, "a.txt", "both\n")
    app(repo, "stage")
    want("merged", order(repo, "merged").startswith("made"))
    want("two parents", git(repo, "log", "-1", "--format=%P").strip() == git(repo, "rev-parse", "HEAD~1", "side").replace("\n", " ").strip())
    want("merge over", not os.path.exists(repo + "/.git/MERGE_HEAD") and "merge" not in git(repo, "status"))
    # an author stays when another amends, with both parents
    git(repo, "commit", "-q", "--amend", "--author=Bo <bo@example.com>", "--date=2001-02-03T04:05:06+0530", "-m", "of Bo")
    before = git(repo, "log", "-1", "--format=%an %ae %ad %P %T")
    want("amended", order(repo, "of Bo still", "--amend").startswith("made") and git(repo, "log", "-1", "--format=%an %ae %ad %P %T") == before)
    # others at work
    put(repo, "a.txt", "locked\n")
    open(repo + "/.git/index.lock", "w").close()
    want("locked", "index.lock" in app(repo, "stage", ok=False) and os.path.isfile(repo + "/.git/index.lock"))
    os.remove(repo + "/.git/index.lock")
    # what would be run
    open(repo + "/.git/hooks/pre-commit", "w").write("#!/bin/sh\nexit 1\n")
    want("hook", "stopped" in order(repo, "x", "--all") and git(repo, "status", "--porcelain") == " M a.txt\n")
    want("without it", order(repo, "x", "--all", "--anyway").startswith("made"))
    os.remove(repo + "/.git/hooks/pre-commit")
    git(repo, "config", "commit.gpgSign", "true")
    want("signed", "stopped" in order(repo, "x", "--amend"))
    git(repo, "config", "--unset", "commit.gpgSign")
    put(repo, ".gitattributes", "*.psd filter=lfs\n")
    put(repo, "big.psd", "big")
    want("filter", "filter `lfs`" in app(repo, "stage", ok=False) and git(repo, "diff", "--cached", "--name-only") == "")
    os.remove(repo + "/big.psd")
    app(repo, "stage")
    # in a linked worktree, on no branch, and then on one with a slash
    git(repo, "worktree", "add", "-q", "--detach", "../linked")
    linked = top + "/linked"
    put(linked, "new/file", "x\n")
    want("in a worktree", order(linked, "detached", "--all").startswith("made"))
    want("only there", git(linked, "log", "-1", "--format=%s") == "detached\n" and git(repo, "log", "-1", "--format=%s") != "detached\n")
    git(linked, "checkout", "-qb", "a/b/c")
    git(repo, "pack-refs", "--all")
    put(linked, "new/file", "y\n")
    want("packed branch", order(linked, "slash", "--all").startswith("made") and git(repo, "log", "-1", "--format=%s", "a/b/c") == "slash\n")
    # a submodule: what it is at is staged, and what is only changed in it not
    env["GIT_ALLOW_PROTOCOL"] = "file"
    git(repo, "submodule", "--quiet", "add", linked, "sub")
    git(repo, "commit", "-qm", "sub")
    sub = repo + "/sub"
    put(sub, "new/file", "z\n")
    want("dirty submodule", "committed there first" in app(repo, "stage", "sub", ok=False))
    want("in a submodule", order(sub, "of sub", "--all").startswith("made"))
    app(repo, "stage")
    want("submodule staged", git(repo, "ls-files", "-s", "sub").split()[1] == git(sub, "rev-parse", "HEAD").strip())
    # a rebase that stopped
    git(repo, "commit", "-qm", "sub two")
    os.makedirs(repo + "/.git/rebase-merge")
    want("rebase", "rebase is not finished" in order(repo, "x", "--amend"))
    os.rmdir(repo + "/.git/rebase-merge")
    # nothing goes through a link to what is outside
    put(top, "outside/file", "mine\n")
    put(repo, "in/file", "theirs\n")
    git(repo, "add", "in")
    git(repo, "commit", "-qm", "in")
    shutil.rmtree(repo + "/in")
    os.symlink("../outside", repo + "/in")
    said = app(repo, "restore", "in/file", ok=False)
    want("through a link", "behind a link" in said and open(top + "/outside/file").read() == "mine\n")
    os.remove(repo + "/in")
    git(repo, "checkout", "-q", "--", "in")
    os.remove(repo + "/in/file")
    os.symlink("../../outside/file", repo + "/in/file")
    app(repo, "restore")
    want("a link out of it", open(repo + "/in/file").read() == "theirs\n" and open(top + "/outside/file").read() == "mine\n")
    os.remove(repo + "/in/file")
    os.symlink("../side.txt", repo + "/in/file")
    app(repo, "restore")
    want("a link itself", open(repo + "/side.txt").read() == "x\n" and not os.path.islink(repo + "/in/file") and open(repo + "/in/file").read() == "theirs\n")
    # worktrees: one made here is as one git makes
    trees = top + "/trees"
    git(top, "clone", "-q", "--no-local", repo, trees)
    for k, v in [("user.name", "Ada L"), ("user.email", "ada@example.com")]:
        git(trees, "config", k, v)
    put(trees, "run.sh", "#!/bin/sh\n")
    os.chmod(trees + "/run.sh", 0o755)
    for n in range(300):
        put(trees, f"many/{n % 7}/ü {n}", f"{n}\n" * (n % 9))
    git(trees, "add", ".")
    git(trees, "commit", "-qm", "many")
    ours, theirs = trees + "-x-ours", trees + "-x-theirs"
    want("made", app(trees, "add-tree", "x/ours", ours) == "\n")
    git(trees, "worktree", "add", "-q", "-b", "x/theirs", theirs)
    want("files", files(ours) == files(theirs) and len(files(ours)) > 300)
    a, b = (git(t, "ls-files", "-s") + git(t, "status", "--porcelain=v2") + git(t, "log", "--format=%H", "-1") for t in (ours, theirs))
    want("index", a == b)
    want("listed", git(trees, "worktree", "list", "--porcelain").replace("ours", "theirs").split("\n\n")[1:3] == [git(trees, "worktree", "list", "--porcelain").split("\n\n")[2]] * 2)
    want("lists", sorted(os.listdir(trees + "/.git/worktrees/trees-x-ours")) == sorted(f for f in os.listdir(trees + "/.git/worktrees/trees-x-theirs") if f not in ("ORIG_HEAD", "refs")))
    want("commits in it", order(ours, "x", "--amend").startswith("made") and git(theirs, "log", "-1", "--format=%s") == "many\n")
    want("there already", "there already" in app(trees, "add-tree", "y", ours, ok=False))
    want("on another", "only be in one" in app(trees, "add-tree", "x/ours", trees + "-y", ok=False) and not os.path.exists(trees + "-y") and len(os.listdir(trees + "/.git/worktrees")) == 2)
    # a branch that was fetched, and one that is there
    want("fetched", app(trees, "add-tree", "side", trees + "-side") == "\n" and git(trees, "rev-parse", "--abbrev-ref", "side@{upstream}") == "origin/side\n" and git(trees + "-side", "rev-parse", "HEAD") == git(repo, "rev-parse", "side"))
    git(trees, "branch", "old", "HEAD~2")
    app(trees, "add-tree", "old", trees + "-old")
    want("old", git(trees + "-old", "rev-parse", "HEAD") == git(trees, "rev-parse", "HEAD~2") and git(trees + "-old", "status", "--porcelain") == "")
    # removed, but not with work in it
    put(ours, "new", "x")
    put(ours, "many/0/ü 0", "y")
    want("work in it", app(trees, "drop-tree", ours) == "lost 2\n" and os.path.exists(ours + "/new"))
    want("lost anyway", app(trees, "drop-tree", ours, "--anyway") == "lost 0\n" and not os.path.exists(ours) and not os.path.exists(trees + "/.git/worktrees/trees-x-ours"))
    want("its branch stays", git(trees, "rev-parse", "-q", "--verify", "x/ours") != "")
    git(trees, "worktree", "lock", theirs)
    want("locked", "locked" in app(trees, "drop-tree", theirs, "--anyway", ok=False) and len(files(theirs)) > 300)
    git(trees, "worktree", "unlock", theirs)
    git(theirs, "checkout", "-q", "--detach")
    git(theirs, "commit", "-q", "--allow-empty", "-m", "nowhere else")
    want("a commit of no branch", "no branch has" in app(trees, "drop-tree", theirs, "--anyway", ok=False) and os.path.exists(theirs + "/run.sh"))
    git(theirs, "checkout", "-q", "x/theirs")
    want("the first one", "not a worktree" in app(trees, "drop-tree", trees, "--anyway", ok=False) and os.path.exists(trees + "/run.sh"))
    # a folder that another repository's worktree has by now
    git(repo, "worktree", "add", "-q", "--detach", top + "/theirs2")
    shutil.rmtree(theirs)
    shutil.copytree(top + "/theirs2", theirs, symlinks=True)
    want("of another", "another repository" in app(trees, "drop-tree", theirs, "--anyway", ok=False) and os.path.exists(theirs + "/a.txt"))
    shutil.rmtree(theirs)
    want("gone", app(trees, "drop-tree", theirs) == "lost 0\n" and "theirs" not in git(trees, "worktree", "list"))
    # links, also to nothing and out of it
    for to in ("run.sh", "nowhere", "../outside/file", "/etc/hostname"):
        os.symlink(to, trees + "/link-" + to.replace("/", "-"))
    git(trees, "add", ".")
    git(trees, "commit", "-qm", "link")
    app(trees, "add-tree", "z/ours", ours)
    git(trees, "worktree", "add", "-q", "-b", "z/theirs", theirs)
    want("links", files(ours) == files(theirs) and git(ours, "status", "--porcelain") == "")
    want("links removed", app(trees, "drop-tree", ours) == "lost 0\n" and not os.path.exists(ours) and open(top + "/outside/file").read() == "mine\n")
    # what cannot be made as git would leaves nothing behind
    put(trees, "many/.gitattributes", "0/* filter=lfs\n")
    git(trees, "add", ".")
    git(trees, "commit", "-qm", "lfs")
    want("filter in a tree", "filter `lfs`" in app(trees, "add-tree", "z", trees + "-z", ok=False) and not os.path.exists(trees + "-z") and git(trees, "branch", "--list", "z") == "")
    # branches
    turns = top + "/turns"
    git(top, "clone", "-q", "--no-local", trees, turns)
    for k, v in [("user.name", "Ada L"), ("user.email", "ada@example.com")]:
        git(turns, "config", k, v)
    git(turns, "reset", "-q", "--hard", "origin/x/theirs")
    want("to a fetched one", app(turns, "switch", "old", "refs/remotes/origin/old") == "moved\n" and git(turns, "rev-parse", "--abbrev-ref", "old@{upstream}") == "origin/old\n" and git(turns, "status", "--porcelain") == "")
    want("there is one", "already" in app(turns, "switch", "old", "HEAD", ok=False))
    want("and back", app(turns, "switch", "main") == "moved\n" and git(turns, "status", "--porcelain") == "" and git(turns, "log", "-1", "--format=%s") == "many\n")
    put(turns, "own.txt", "mine\n")
    git(turns, "switch", "-qc", "own")
    git(turns, "add", ".")
    git(turns, "commit", "-qm", "own")
    want("only it has one", app(turns, "switch", "main") == "moved\n" and app(turns, "drop-branch", "own") == "only 1\n")
    put(turns, "own.txt", "other\n")
    want("in the way", app(turns, "switch", "own") == "held false own.txt\n" and open(turns + "/own.txt").read() == "other\n")
    put(turns, ".git/info/exclude", "own.*\n")
    want("ignored", app(turns, "switch", "own") == "moved\n" and open(turns + "/own.txt").read() == "mine\n")
    put(turns, "own.txt", "changed\n")
    want("changed", app(turns, "switch", "main") == "held true own.txt\n" and open(turns + "/own.txt").read() == "changed\n")
    git(turns, "checkout", "-q", "--", ".")
    put(turns, ".git/hooks/post-checkout", "#!/bin/sh\n")
    want("a hook at a switch", app(turns, "switch", "main").startswith("for git") and git(turns, "branch", "--show-current") == "own\n")
    os.remove(turns + "/.git/hooks/post-checkout")
    git(turns, "worktree", "add", "-q", turns + "-main", "main")
    want("open elsewhere", "only be in one" in app(turns, "switch", "main", ok=False))
    put(turns, ".gitattributes", "*.big filter=lfs\n")
    put(turns, "x.big", "big\n")
    git(turns, "add", ".")
    git(turns, "commit", "-qm", "big")
    want("away from a filter", app(turns, "switch", "old").startswith("for git"))
    want("deleted all the same", app(turns, "switch", "new", "HEAD") == "moved\n" and app(turns, "drop-branch", "own", "--anyway") == "only 0\n")
    git(turns, "fsck", "--strict", "--no-dangling")
    want("nothing left", "prunable" not in git(trees, "worktree", "list", "--porcelain") and git(trees, "worktree", "prune", "-n", "-v") == "")
    for at in (repo, linked, sub, trees):
        git(at, "fsck", "--strict", "--no-dangling")
    return failed


bad = steps = 0
for f in hard():
    bad += 1
    print("WRONG", f)
with ThreadPoolExecutor(os.cpu_count()) as pool:
    for seed, log, what, want, got in pool.map(run, range(seeds)):
        if what is None:
            steps += got
            continue
        bad += 1
        print(f"DIFFERENT {seed}: {what}\n  after {log}\n  git: {want}\n  app: {got}")
if bad:
    print(f"{bad} are wrong; the repositories are in {top}")
    sys.exit(1)
shutil.rmtree(top)
print(f"ok: {steps} steps in {seeds} repositories ({kind})")
