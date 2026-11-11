#!/usr/bin/env python3
"""merge.py OUT DIR...: put the trials of several run directories of the same corpus into OUT, and write its report.
When two directories hold the same cell (dialect, sender, reader), the first one named wins."""
import importlib.machinery, importlib.util, os, sys
sys.dont_write_bytecode = True
gate = os.path.expanduser("~/src/sys/agent-mail/.worktrees/dialects/dialects/dialect-gate")
l = importlib.machinery.SourceFileLoader("g", gate); g = importlib.util.module_from_spec(importlib.util.spec_from_loader("g", l)); l.exec_module(g)
out, dirs = sys.argv[1], sys.argv[2:]
meta, trials, owner = None, [], {}
for d in dirs:
    m = g.load_meta(d)
    if m is None:
        print("skip (no run):", d); continue
    if meta is None:
        meta = {"seed": m["seed"], "count": m["count"], "dialects": {}}
    assert (m["seed"], m["count"]) == (meta["seed"], meta["count"]), d
    for name, h in m["dialects"].items():
        assert meta["dialects"].setdefault(name, h) == h, (d, name)
    for t in g.load_trials(d):
        if owner.setdefault((t.dialect, t.sender, t.reader), d) == d:
            trials.append(t)
os.makedirs(out, exist_ok=True)
g.write_run(out, meta, trials)
cells = g.write_report(out)
print(len(cells), "cells;", sum(c.verdict == "admitted" for c in cells), "admitted")
