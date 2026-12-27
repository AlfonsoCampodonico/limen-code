#!/usr/bin/env python3
"""A file changed twice in one second, to the same size, stays seen by git.

    limen build probe.lmn -o build/probe
    python3 dev/same_second.py build/probe

git stages the file, it changes again in that second, and then this app stages
another one, which makes the index newer. `git diff` must still name the first.
"""
import os, subprocess, sys, tempfile, time
G=["/usr/bin/git","-c","user.name=a","-c","user.email=a@b"]
def g(d,*a): return subprocess.run([*G,"-C",d,*a],capture_output=True,text=True,check=True).stdout
def at(p,t): os.utime(p,ns=(t,t))
bad=0
for big in (False,True):
  d=tempfile.mkdtemp(); g(d,"init","-q")
  for i in range(300 if big else 1): open(f"{d}/f{i}","w").write(f"{i}\n")
  open(f"{d}/a","w").write("one\n"); open(f"{d}/b","w").write("b\n")
  s=(int(time.time())-20)*10**9
  for n in os.listdir(d):
    if n!=".git": at(f"{d}/{n}",s-10**10)
  g(d,"add","-A"); g(d,"commit","-qm","x")
  open(f"{d}/a","w").write("two\n"); at(f"{d}/a",s+10**8); g(d,"add","a"); at(f"{d}/.git/index",s+5*10**8)
  open(f"{d}/a","w").write("six\n"); at(f"{d}/a",s+8*10**8)
  open(f"{d}/b","w").write("bb\n"); at(f"{d}/b",s-5*10**9)
  print("before",g(d,"diff","--name-only").split())
  r=subprocess.run([sys.argv[1],"--grant","fs=/","--",d,"stage","b"],capture_output=True,text=True)
  if r.returncode: print(r.stderr)
  now=g(d,"diff","--name-only").split(); print("after",now); bad|= now!=["a"]
sys.exit(bad)
