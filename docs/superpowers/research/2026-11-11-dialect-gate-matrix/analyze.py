#!/usr/bin/env python3
"""analyze.py DIR: per cell, token saving split into input and output, bytes, and every wrong answer."""
import importlib.machinery, importlib.util, os, sys, statistics, collections
sys.dont_write_bytecode = True
gate = os.path.expanduser("~/src/sys/agent-mail/.worktrees/dialects/dialects/dialect-gate")
l = importlib.machinery.SourceFileLoader("g", gate); g = importlib.util.module_from_spec(importlib.util.spec_from_loader("g", l)); l.exec_module(g)
d = sys.argv[1]; meta = g.load_meta(d); corpus = {m.id: m for m in g.make_corpus(meta["seed"], meta["count"])}
groups = collections.defaultdict(list)
for t in g.load_trials(d): groups[(t.sender, t.reader, t.dialect)].append(t)
shown = set()
for (s, r, dia), ts in groups.items():
    real = {t.message_id: t for t in ts if t.role == "real" and not t.error}
    doc = {t.message_id: t for t in ts if t.role == "doc" and not t.error}
    ids = [i for i in real if i in doc and None not in (real[i].tokens_in, doc[i].tokens_in)]
    if ids:
        din = [doc[i].tokens_in - real[i].tokens_in for i in ids]; dout = [doc[i].tokens_out - real[i].tokens_out for i in ids]
        se = lambda v: 2 * statistics.stdev(v) / len(v) ** 0.5 if len(v) > 1 else float("nan")
        print(f"{s[:10]} -> {r[:10]} {dia}: n={len(ids)} input saving {statistics.mean(din):+.1f} ± {se(din):.1f}; output saving {statistics.mean(dout):+.1f} ± {se(dout):.1f}; mean out real {statistics.mean(real[i].tokens_out for i in ids):.0f} doc {statistics.mean(doc[i].tokens_out for i in ids):.0f}")
    for t in ts:
        if t.error or t.role not in ("real", "plain"): continue
        if t.role == "plain" and (r, t.message_id) in shown: continue
        for p in corpus[t.message_id].probes:
            if not t.correct.get(p.id):
                if t.role == "plain": shown.add((r, t.message_id))
                print(f"   wrong {t.role} {t.message_id} [{p.kind}] {p.question[:46]} | exp {p.expected} | got {(t.answers or {}).get(p.id)}")
