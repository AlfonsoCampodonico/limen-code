"""Makes the databases the tests read. test/agents.db and its log are as they are
on the disk while another program has them open and has just written to them.
test/opencode.db has made-up sessions in OpenCode's tables."""
import json
import os
import shutil
import sqlite3
import sys
import tempfile

out = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "..", "test")
with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "agents.db")
    db = sqlite3.connect(path, isolation_level=None)
    db.execute("pragma page_size = 1024")
    db.execute("pragma journal_mode = wal")
    db.execute("pragma wal_autocheckpoint = 0")
    db.execute("begin")
    db.execute("create table many (`id` integer primary key, `name` text not null, `kind` text, `n` integer)")
    db.executemany("insert into many (name, kind, n) values (?, ?, ?)", [(f"name {i}", f"kind {i % 10}", -i) for i in range(900)])
    db.execute("create index many_kind on many (kind, name)")
    db.execute("create table long (text text, last integer)")
    db.execute("insert into long values (?, 7), ('short', 8)", ("0123456789" * 3000,))
    db.execute("commit")
    db.execute("pragma wal_checkpoint(truncate)")
    db.execute("update many set name = 'another' where id = 1")
    db.execute("insert into long values ('later', 9)")
    shutil.copy(path, out)
    shutil.copy(path + "-wal", out)
    db.close()

    path = os.path.join(d, "opencode.db")
    db = sqlite3.connect(path)
    db.executescript("""
        create table session (`id` text primary key, `parent_id` text, `directory` text not null, `title` text not null, `time_updated` integer not null, `time_archived` integer);
        create table message (`id` text primary key, `session_id` text not null, `time_created` integer not null, `data` text not null);
        create table part (`id` text primary key, `message_id` text not null, `data` text not null);
        create index message_session_time_created_id_idx on message (session_id, time_created, id);
        create index part_message_id_id_idx on part (message_id, id);
    """)
    now = 1700000000000
    db.executemany("insert into session values (?, ?, ?, ?, ?, ?)", [
        ("ses_1", None, "/w/one", "Done one", now, None),
        ("ses_2", None, "/w/two", "Working one", now + 5000, None),
        ("ses_3", "ses_1", "/w/one", "Started by another", now, None),
        ("ses_4", None, "/w/one", "Put away", now, now),
        ("ses_5", None, "/w/one", "Old", now - 10**9, None),
    ])
    n = 0
    def say(session, message, parts):
        global n
        n += 1
        db.execute("insert into message values (?, ?, ?, ?)", (f"msg_{n}", session, now + n, json.dumps(message)))
        for i, p in enumerate(parts):
            db.execute("insert into part values (?, ?, ?)", (f"prt_{n}_{i}", f"msg_{n}", json.dumps(p)))
    def tool(name, status, given, **more):
        return {"type": "tool", "tool": name, "state": {"status": status, "input": given, **more}}
    say("ses_1", {"role": "user"}, [{"type": "text", "text": "Make it"}, {"type": "text", "synthetic": True, "text": "not said"}])
    say("ses_1", {"role": "assistant", "time": {"completed": 1}, "finish": "stop"}, [
        {"type": "step-start"},
        tool("write", "completed", {"filePath": "/w/one/a.txt", "content": "one\n"}),
        tool("edit", "completed", {"filePath": "/w/one/b.txt"}, metadata={"diff": "Index: b\n--- b\n+++ b\n@@ -1 +1 @@\n-x\n+y"}),
        {"type": "text", "text": "There it is."},
    ])
    say("ses_2", {"role": "assistant", "time": {}}, [tool("bash", "running", {"command": "make"})])
    db.commit()
    db.close()
    shutil.copy(path, out)
