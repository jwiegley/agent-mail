# Dialect Gate (Phase 0) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the harness that measures, for an ordered pair of models, whether a mail dialect is read as correctly as plain English and for fewer tokens, and run it on a pilot set of this fleet's models.

**Architecture:** One stdlib-only Python program, `dialects/dialect-gate`, in the style of `agent-mail` and `steward/steward-signals`: argparse commands and a built-in `self-test`. It generates a synthetic corpus whose facts are known by construction, has a sender model rewrite each message into a dialect, has a reader model answer closed probes about it, and scores the answers without any model as judge. Models are reached through configured runners: an OpenAI-compatible HTTP runner for local models and a command runner for subscription CLIs.

**Tech Stack:** Python 3 standard library only (`#!/usr/bin/env -S python3 -I`), `urllib` for HTTP, `subprocess` for CLIs. No pytest; checks live in the program's `self-test`, as in `agent-mail`.

**Spec:** `docs/superpowers/specs/2026-11-10-agent-mail-dialects-design.md`, sections 5.3, 5.6 and 6 (phase 0), and John's decisions in section 9.

## Global Constraints

- Phase 0 changes nothing in `agent-mail`, `README.md` or `steward/`. All new files are under `dialects/` and `docs/superpowers/`.
- Standard library only. The program runs as `python3 -I dialects/dialect-gate`.
- The harness never reads `~/Mailbox` and never sends mail. Its corpus is synthetic.
- No metered API calls (decision 4). Hosted models are reached only through subscription CLIs. The HTTP runner refuses any base URL whose host is `api.openai.com`, `api.anthropic.com`, `openrouter.ai` or a subdomain of one, and any runner entry without `"metered": false`.
- A key is read from the environment variable a runner entry names. It is never written to a file, a log, a cache record or an error message.
- A dialect document is at most 2,048 bytes of UTF-8, and `sanitize(doc) == doc` under `agent-mail`'s own `sanitize`.
- A dialect's hash is the first 12 hex digits of the SHA-256 of its document's bytes.
- Admission, copied from the spec: identifier exactness of 100%; atom retention of at least 99% over at least 200 probes; total tokens (input plus reasoning) below plain's. Anything else is not admitted.
- Probes run on the text as `receive` prints it: every rewrite passes through `sanitize` before a reader sees it.
- Signed commits on `work/dialects`. Nothing is pushed.
- Run data goes under `~/.cache/dialect-gate/`, never `/tmp`. Runner configuration is `~/.config/dialect-gate/runners.json`, outside the repository.

## Review Focus

1. A reader wraps its JSON answer in a code fence or adds prose around it. Expected: the answer is still parsed; only a reply with no JSON object counts as unparsed. (Task 4)
2. A CLI runner exits non-zero or prints a quota or login message. Expected: the call is an error, never an answer; a pair with any errored call is reported `incomplete` and is not admitted. (Tasks 3 and 5)
3. A runner reports no token usage. Expected: tokens are `unmeasured`, and an unmeasured pair is never admitted on the accuracy scores alone. (Tasks 3 and 5)
4. A sender returns an empty rewrite, a refusal, or the plain original unchanged. Expected: empty and refusal count as failed messages, not skipped ones; an unchanged original is flagged `not_rewritten` and excluded from the dialect's token saving. (Task 4)
5. A run is interrupted and started again. Expected: finished calls are reused from the cache, no call is counted twice, and the scores equal those of an uninterrupted run. (Task 3)

---

## File structure

| File | Responsibility |
|---|---|
| `dialects/dialect-gate` | The whole harness: corpus, runners, round trip, scoring, admission, operator cost, self-test |
| `dialects/dense-1.md` | The `dense/1` dialect document (draft of spec 5.3) |
| `dialects/free-1.md` | The `free/1` dialect document |
| `dialects/README.md` | How to configure runners and run the gate; what the outputs mean |
| `docs/superpowers/research/2026-11-10-dialect-gate/` | The pilot's committed report and matrix |

The program is one file because the repository's programs are; its sections are, in order: constants, dialect documents, corpus, runners, round trip, scoring, admission, operator cost, commands, self-test.

---

### Task 1: Program skeleton, dialect documents and hashes

**Files:**
- Create: `dialects/dialect-gate`, `dialects/dense-1.md`, `dialects/free-1.md`

**Interfaces:**
- Produces: `sanitize(text: str) -> str`, loaded from the sibling `../agent-mail` with `importlib.machinery.SourceFileLoader`; `dialect_hash(doc: bytes) -> str`; `load_dialect(path: str) -> Dialect` where `Dialect = namedtuple("Dialect", "name hash text")` and `name` is the file's stem with its last `-` turned into `/` (`dense-1.md` gives `dense/1`); `PLAIN = Dialect("plain", "", "")`; the self-test helpers `ok(cond, what)`, `section(name)` and `self_test(names) -> int`, with the output lines `dialect-gate self-test: N checks passed` and `dialect-gate self-test FAILED: <what>`; commands `hash FILE` and `self-test [SECTION ...]`.

- [ ] **Step 1: Write the `dialects` self-test section.** Checks: `dialect_hash(b"abc") == "ba7816bf8f01"`; each of `dense-1.md` and `free-1.md` loads, is at most 2,048 bytes, decodes as UTF-8 and satisfies `sanitize(text) == text`; `load_dialect("…/dense-1.md").name == "dense/1"`; a 2,049-byte document is refused with a `GateError` naming the limit; `sanitize("a\x1b[31mb‮c") == "ab�c"`; `self-test nosuch` exits 2 and names the sections.
- [ ] **Step 2: Run it.** `python3 -I dialects/dialect-gate self-test dialects` fails: the program does not exist.
- [ ] **Step 3: Write the skeleton and the two documents.** `dense-1.md` is spec 5.3's grammar as a document a model reads: marks, relations, tags, literals, scope, close, escape, in that order, with one three-line example. `free-1.md` states: no grammar; write whatever the reader will decode best; anything in backticks is verbatim and never abbreviated, translated or reflowed; the text must be plain UTF-8 that survives the removal of control and bidi characters; no base64, compression or encryption; a plain English line is always legal.
- [ ] **Step 4: Run it.** `python3 -I dialects/dialect-gate self-test dialects` prints `dialect-gate self-test: 8 checks passed` (the count may differ; the line must say passed).
- [ ] **Step 5: Commit** the three files.

### Task 2: The synthetic corpus

**Files:**
- Modify: `dialects/dialect-gate`

**Interfaces:**
- Produces: `Fact = namedtuple("Fact", "mark text literals basis")`, where `mark` is one of `ask did state notdone unknown observed next`, `literals` is a tuple of verbatim strings and `basis` is one of `ran read told infer guess none`; `Probe = namedtuple("Probe", "id kind question options expected")`, where `kind` is `literal`, `choice` or `action`, and `options` is a tuple of `(key, text)` pairs, empty for `literal`; `Message = namedtuple("Message", "id verb subject plain facts probes")`; `make_corpus(seed: int, count: int) -> list[Message]`; command `corpus --seed N --count K --out FILE` writing one JSON object per line.

Decisions the generator must follow:
- Verbs cycle through `DONE`, `CLAIM`, `UPDATE`, `BLOCKED`, `QUESTION` and `REQUEST` (a direct-mail ask). Each message has 6 to 9 facts and exactly 8 probes: at least 3 `literal`, at least 3 `choice`, exactly 1 `action`.
- `plain` is English prose in the style of the fleet's posts: a `slug:` line, a `refs:` line, then sentences rendered from the facts through at least two phrasings per mark, chosen by the seed.
- Hard atoms, each in at least one message in five: two 8-hex commit hashes that differ in one character; a negated instruction ("do not rebase"); a number with a unit (`30 s`, `8 KiB`); a UTC deadline; a gate that was not run; a claim whose basis is `told` or `infer`.
- A `literal` probe asks for one identifier by its role ("Which commit is ready to publish?"), never by position. A `choice` probe on basis offers `ran`, `read`, `told`, `infer`, `guess` and `not stated`. The `action` probe offers four next actions for the receiver, one correct.
- The same `(seed, count)` gives the same corpus on every run and host: use `random.Random(seed)` only, never `hash()`.

- [ ] **Step 1: Write the `corpus` self-test section.** Checks: `make_corpus(7, 30) == make_corpus(7, 30)`; `make_corpus(7, 30) != make_corpus(8, 30)`; every message has 8 probes with the kind counts above; every literal of every fact occurs verbatim in that message's `plain`; every `literal` probe's `expected` is one of the message's literals; every `choice` and `action` probe's `expected` is one of its option keys; in 30 messages each hard atom occurs at least 6 times; at least one message holds two hashes at Hamming distance 1; the `corpus` command's file has `count` lines that `json.loads` each accept.
- [ ] **Step 2: Run it** and see it fail on `make_corpus` undefined.
- [ ] **Step 3: Implement** the fact pools, the two-phrasing renderers, the probe builders and `make_corpus`.
- [ ] **Step 4: Run it** and see `corpus` pass.
- [ ] **Step 5: Commit.**

### Task 3: Runners and the call cache

**Files:**
- Modify: `dialects/dialect-gate`

**Interfaces:**
- Produces: `Reply = namedtuple("Reply", "text input_tokens output_tokens error")`, where the token fields are `int` or `None` and `error` is `None` or a short string; `load_runners(path: str) -> dict[str, Runner]`; `Runner.call(prompt: str) -> Reply`; `Runner.model: str`, the model's name as the matrix shows it; `CallCache(path: str)` with `get(runner_id: str, prompt: str) -> Reply | None` and `put(runner_id: str, prompt: str, reply: Reply)`, backed by an append-only JSONL file keyed by `sha256(runner_id + "\0" + prompt)`; `cached_call(cache, runner_id, runner, prompt) -> Reply`, which never caches a reply whose `error` is set.

Runner entries in `runners.json`, by `kind`:

```json
{"qwen":   {"kind": "openai", "model": "<id>", "base_url": "http://<host>:<port>/v1",
            "key_env": "DIALECT_GATE_OMLX_KEY", "metered": false, "timeout": 600},
 "claude": {"kind": "cmd", "model": "<name>", "argv": ["claude", "-p", "--output-format", "json"],
            "parse": "claude-json", "metered": false, "timeout": 600},
 "codex":  {"kind": "cmd", "model": "<name>", "argv": ["codex", "exec", "-"],
            "parse": "text", "metered": false, "timeout": 600}}
```

- `openai` posts `{"model", "messages": [{"role": "user", "content": prompt}], "temperature": 0}` to `<base_url>/chat/completions` and reads `choices[0].message.content` and `usage.prompt_tokens` / `usage.completion_tokens`. `key_env` is optional.
- `cmd` runs `argv` with the prompt on stdin, in a fresh empty temporary directory as its working directory, with every environment variable whose name starts with `AGENTDECK_`, `AGENT_MAIL_` or `CLAUDE_JOB` removed. `parse: "text"` takes stdout as the answer with tokens `None`. `parse: "claude-json"` takes the answer and the usage from the CLI's JSON; its field names are fixed in Task 7, where the real output is observed, and until then the parser is exercised on a recorded fixture.
- A `fake` kind, for the self-test only, takes `"replies": {substring: reply text}` and optional `"tokens_per_char"`.

- [ ] **Step 1: Write the `runners` self-test section.** Checks: an entry without `"metered": false` is refused; `base_url` `https://api.openai.com/v1`, `https://openrouter.ai/api/v1` and `https://eu.api.anthropic.com` are each refused, and `http://127.0.0.1:8000/v1` is accepted; a `cmd` runner with `argv` `["sh", "-c", "cat; pwd; env"]` returns the prompt, a working directory that is empty and not the caller's, and no `AGENTDECK_` or `AGENT_MAIL_` variable even when the caller set `AGENTDECK_TITLE`; `argv` `["sh", "-c", "echo quota exceeded; exit 3"]` gives `Reply.error` set and `text == ""`; a `cmd` runner past its `timeout` gives `error == "timeout"`; the `openai` runner against a `http.server` thread in the test returns the content and both token counts, and sends `Authorization: Bearer <value>` only when `key_env` is set; the key's value appears in no cache line and no error text; a reply with `error` is not cached, a good one is, and a second `cached_call` with the same prompt makes no second call (Review Focus 5); a cache file with a truncated last line still loads its complete lines.
- [ ] **Step 2: Run it** and see it fail.
- [ ] **Step 3: Implement** the three kinds, the guard, the environment scrub and the cache.
- [ ] **Step 4: Run it** and see `runners` pass.
- [ ] **Step 5: Commit.**

### Task 4: The round trip and its scores

**Files:**
- Modify: `dialects/dialect-gate`

**Interfaces:**
- Consumes: `Message`, `Probe`, `Dialect`, `PLAIN`, `sanitize`, `cached_call`, `Reply`.
- Produces: `rewrite_prompt(dialect: Dialect, message: Message) -> str`; `read_prompt(dialect: Dialect, body: str, probes: tuple[Probe, ...]) -> str`; `parse_answers(text: str) -> dict[str, str] | None`; `Trial = namedtuple("Trial", "message_id dialect sender reader role body flags answers correct tokens_in tokens_out error")`, where `role` is `real`, `plain` or `other`, `flags` is a tuple drawn from `literal_dropped not_rewritten empty_rewrite unparsed`, `correct` maps probe id to bool, and the token fields are the reader's; `run_pair(corpus, dialect, sender_id, reader_id, runners, cache) -> list[Trial]`.

Decisions:
- `rewrite_prompt` gives the dialect document, then the plain message, and asks for the rewritten body only. `read_prompt` gives the dialect document (nothing for `PLAIN`), the body, the probes with their option keys, and asks for one JSON object `{"answers": {"<probe id>": "<literal or option key>"}}` and nothing else. Neither prompt names the expected answers or the facts.
- For each message, `run_pair` makes three reader calls: `real` on `sanitize(rewrite)`; `plain` on the plain original with `PLAIN`; `other` on the sanitized rewrite of the next message in the corpus, with this message's probes (the guess control). `plain` trials depend on the reader only, so the cache makes them shared across senders and dialects.
- A `literal` answer is correct when it equals `expected` after stripping whitespace and surrounding backticks or quotes; no case folding and no prefix match. A `choice` or `action` answer is correct when it equals the expected key.
- `parse_answers` takes the first balanced `{...}` in the reply that `json.loads` accepts and that has an `answers` object, so fenced or prose-wrapped JSON still parses (Review Focus 1). No JSON object gives `None`: every probe wrong, flag `unparsed`.
- An empty rewrite or one that `sanitize` reduces to whitespace is flagged `empty_rewrite`, and the `real` trial scores every probe wrong without a reader call. A rewrite equal to the plain original after whitespace normalization is flagged `not_rewritten`. A rewrite missing any fact literal verbatim is flagged `literal_dropped`; the reader is still asked (Review Focus 4).
- A reply with `error` set gives a `Trial` with `error` set and `correct` empty.

- [ ] **Step 1: Write the `roundtrip` self-test section**, all with `fake` runners. Checks: a sender that returns the plain text and a reader that answers every probe correctly give 100% on `real` and `plain` and the flag `not_rewritten`; a reader whose answer to one hash probe changes one character scores that probe wrong; an answer `` `1a2b3c4d` `` and an answer `"1a2b3c4d"` both score correct for `1a2b3c4d`, and `1A2B3C4D` scores wrong; a reply of prose, then a fenced JSON object, parses; a reply with no JSON gives `unparsed` and 0 of 8; a sender that drops a literal gives `literal_dropped`; a sender that returns `""` gives `empty_rewrite`, 0 of 8 and no reader call for `real`; a rewrite holding `\x1b[2J` reaches the reader without it; no prompt marks which option is expected, and a `literal` probe's `expected` value occurs in a read prompt only inside the body; a runner error gives a `Trial` with `error` and no `correct` entries.
- [ ] **Step 2: Run it** and see it fail.
- [ ] **Step 3: Implement** the prompts, the parser, the flags and `run_pair`.
- [ ] **Step 4: Run it** and see `roundtrip` pass.
- [ ] **Step 5: Commit.**

### Task 5: Aggregation, admission and the report

**Files:**
- Modify: `dialects/dialect-gate`
- Create: `dialects/README.md`

**Interfaces:**
- Consumes: `Trial`, `Dialect`.
- Produces: `Cell = namedtuple("Cell", "sender reader dialect hash probes retention identifier_exactness action_match guess_rate plain_retention tokens tokens_plain flags errors verdict reasons")`; `score(trials: list[Trial], corpus, dialect) -> Cell`; `ADMIT_RETENTION = 0.99`, `ADMIT_MIN_PROBES = 200`; commands `run --runners FILE --dialect FILE --sender ID --reader ID --seed N --count K --out DIR` and `report DIR`, which write `DIR/trials.jsonl`, `DIR/matrix.json`, `DIR/REPORT.md` and `DIR/admissions.json`.

Decisions:
- `retention` is correct probes over all probes of `real` trials. `identifier_exactness` is the same over `literal` probes. `action_match` is the share of messages whose `action` answer on `real` equals the reader's own answer on `plain`. `guess_rate` is `retention` computed over `other` trials. `plain_retention` is `retention` over `plain` trials.
- `tokens` is the sum over `real` trials of reader `tokens_in + tokens_out`; `tokens_plain` the same over `plain` trials. The dialect document is in every `real` prompt, so its cost counts against the dialect in full: a dialect must win with its document resent each time.
- `verdict` is `admitted` only when all hold: no trial has `error`; every token field is measured; `probes >= 200`; `identifier_exactness == 1.0`; `retention >= 0.99`; `tokens < tokens_plain`. Otherwise it is `incomplete` when any trial errored, `unmeasured` when accuracy passes but a token field is `None`, and `refused` in every other case; `reasons` names each failed condition (Review Focus 2 and 3).
- `admissions.json` is a list of `{"sender": <model>, "reader": <model>, "dialect": <name>, "hash": <hash>}`, one per admitted cell, sorted. `REPORT.md` is one table row per cell with every `Cell` field, then the plain baseline per reader, then the flags.
- `dialects/README.md` says how to write `runners.json`, how to run a pair, what each column means, and that the corpus is synthetic.

- [ ] **Step 1: Write the `admission` self-test section**, building `Trial` lists by hand. Checks: 200 probes, 198 correct, all literals correct, `tokens` 1 below `tokens_plain` gives `admitted`; 197 correct gives `refused` with a reason naming retention; 192 probes all correct gives `refused` naming the probe count; one wrong `literal` probe among 400 probes gives `refused` naming identifier exactness even though retention is 99.75%; `tokens == tokens_plain` gives `refused`; one `None` token field with perfect scores gives `unmeasured`; one errored trial gives `incomplete`; `admissions.json` lists only admitted cells; `report` on a directory written by `run` with `fake` runners produces the four files, and `matrix.json` round-trips through `json.loads`.
- [ ] **Step 2: Run it** and see it fail.
- [ ] **Step 3: Implement** `score`, `run`, `report` and the README.
- [ ] **Step 4: Run** `python3 -I dialects/dialect-gate self-test` and see every section pass.
- [ ] **Step 5: Commit.**

### Task 6: Operator cost

**Files:**
- Modify: `dialects/dialect-gate`

**Interfaces:**
- Consumes: `Runner`, `cached_call`.
- Produces: `operator_cost(runner_id, runner, cache, candidates: list[tuple[str, str]]) -> list[tuple[str, str, int | None]]`, where a candidate is `(operator, word)` such as `("->", "leads to")` and the result's number is the operator's input tokens minus the word's; command `opcost --runners FILE --reader ID --candidates FILE --out FILE`.

Decision: the cost of a string is `input_tokens` of a prompt holding 40 lines of `alpha <string> beta` minus `input_tokens` of 40 lines of `alpha beta`, divided by 40 and rounded. A runner without usage gives `None`. The candidates file is one `operator<TAB>word` per line; the shipped default list holds every mark and relation of `dense-1.md` beside its English word, and the Unicode alternatives `→ ← ⇒ ∅ ✓`.

- [ ] **Step 1: Write the `opcost` self-test section.** With a `fake` runner at 1 token per 4 characters: `("->", "leads to")` gives a negative number; a runner with no usage gives `None`; the default candidates cover every mark and relation in `dense-1.md`.
- [ ] **Step 2: Run it** and see it fail.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run it** and see it pass.
- [ ] **Step 5: Commit.**

### Task 7: Live runners on Hera

**Files:**
- Create: `~/.config/dialect-gate/runners.json` (outside the repository)
- Modify: `dialects/dialect-gate` (the `claude-json` parser, if the observed output differs from the fixture), `dialects/README.md`

No task before this one touches a real model. This task establishes each runner's behavior by observation, as the nix repository's rule on client behavior requires.

- [ ] **Step 1: Find the local endpoint.** Read the oMLX base URL and the two model ids (Qwen3.8-27B and GLM-5.3-Flash) from Pi's `omlx-hera` provider definition in nix-config, and whether it needs a key. Write the `qwen` and `glm` entries. Do not print a key.
- [ ] **Step 2: Smoke the local runners.** `python3 -I dialects/dialect-gate run … --sender qwen --reader qwen --count 2 --out ~/.cache/dialect-gate/smoke-qwen` finishes with 6 reader calls, no errors and measured tokens. Run one model at a time; never two local runs at once.
- [ ] **Step 3: Observe the Claude CLI.** Run `claude -p --output-format json` once by hand, in an empty directory with the `AGENTDECK_*` variables unset, on a one-line prompt. Record which fields hold the answer and the usage, replace the fixture in the `runners` section with the observed shape (text shortened), and make `claude-json` count input tokens as the sum of the uncached, cache-read and cache-creation fields. Confirm with `pgrep` that no second `agent-mail` reader for a live session's name was started by the call.
- [ ] **Step 4: Observe the Codex CLI** the same way, and write its entry: `parse: "text"` unless its output carries usage in a stable field, in which case add a `codex-json` parser with a recorded fixture.
- [ ] **Step 5: Smoke each hosted runner** with `--count 2`, as in step 2. A runner that cannot report tokens stays in the matrix as `unmeasured`.
- [ ] **Step 6: Run** `self-test`, then **commit** the parser and README changes.

### Task 8: Operator study and the pilot matrix

**Files:**
- Modify: `dialects/dense-1.md` (only if step 1 says so)
- Create: `docs/superpowers/research/2026-11-10-dialect-gate/REPORT.md`, `matrix.json`, `admissions.json`, `opcost.tsv`

- [ ] **Step 1: Operator cost.** Run `opcost` on every runner that reports usage. Where an ASCII operator of `dense-1.md` costs more tokens than its word on any measured model, replace it with the word in `dense-1.md`. Any edit gives the document a new hash; note the old and new hash in the report.
- [ ] **Step 2: The pilot.** With `--seed 1 --count 30` (240 probes per cell), run `dense/1` and `free/1` for these ordered pairs: claude to claude, qwen to qwen, glm to glm, claude to qwen, qwen to claude, claude to glm, and codex to claude and claude to codex if Task 7 gave Codex a working runner. Local runs go one at a time.
- [ ] **Step 3: Check the controls before reading any result.** For every reader, `plain_retention` must be at least 95% and `guess_rate` at most 40%; a reader outside either bound means the corpus or the prompts are wrong for it, and its cells are reported as invalid, not as refused.
- [ ] **Step 4: Write the report**: the matrix, the plain baseline per reader, the flags, every `incomplete` or `unmeasured` cell with its cause, the calls made per runner, and what the numbers do and do not show (one synthetic corpus, one seed).
- [ ] **Step 5: Commit** the research directory and any `dense-1.md` change, then tell John the result and mail mail-dev the report's path.

## Coverage of the spec

| Spec | Task |
|---|---|
| 5.3 `dense/1` draft, 5.2 `free/1`, document limit and hash | 1 |
| 5.6 corpus with hard atoms | 2 |
| 5.6 procedure, controls, "what the reader sees" | 4 |
| 5.6 scores and admission | 5 |
| 5.3 "the final set is chosen by measuring", 6 phase 0 tokenizer study | 6, 8 |
| Decision 4, subscription sessions and local models only | 3, 7 |
| 6 phase 0 exit, a pair matrix | 8 |

Not in this plan, by the spec's own phasing: the `Dialect:` header, the registry, `dialect`, `gloss`, capsules, the audit job and negotiated dialects (phases 1 to 3, mail-dev's); real channel posts as corpus (the harness reads no mail; a later run may add them from a session's own archive); writing admissions into nix's `config.json` (phase 1).

## Open point for John at plan review

Decision 4 says hosted models are reached "inside ordinary agent-deck sessions". This plan reaches them by running the subscription CLIs headless (`claude -p`, `codex exec`) from this session, one fresh process per probe set, because a reader must see each message in a fresh context. It spends subscription quota and makes no metered API call. If John wants literal agent-deck child sessions instead, Task 3's `cmd` runner stays and Task 7 changes its `argv`.
