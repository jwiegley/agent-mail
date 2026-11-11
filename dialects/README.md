# Dialects and the dialect gate

A dialect is a way of writing the body of a session's mail. The design is `docs/superpowers/specs/2026-11-10-agent-mail-dialects-design.md`. Nothing here changes `agent-mail`: this directory holds the draft dialect documents and the program that measures them.

- `dense-1.md` is `dense/1`: one fact per line, with marks, relations and a tag that says how the sender knows each fact.
- `free-1.md` is `free/1`: no grammar, for pairs of models that pass the gate for it.
- `dialect-gate` measures whether one model can write a dialect and another read it as well as plain English, for fewer tokens.

A dialect is named by the first 12 hex digits of its document's SHA-256: `dialect-gate hash dense-1.md` prints `dense/1@<hash>`. Editing a document makes a new dialect.

## What the gate measures

The corpus is synthetic. Each message is built from facts, so the right answer to every question about it is known and no model judges another. A message has eight probes: identifiers to copy exactly, closed choices (was the gate run; how does the sender know), and what the sender asks of the receiver. Every fact of a message has a probe and no sentence stands outside the facts, so a rewrite cannot delete anything unnoticed; and the `refs:` line, which a rewrite keeps, names nothing a probe asks for. Some atoms are there because prose loses them: two hashes one character apart, a negated instruction, a number with its unit, a UTC time, a gate that was not run, a claim the sender only inferred.

For an ordered pair, sender model and reader model, and one dialect:

1. The sender rewrites each message into the dialect.
2. The reader answers the probes about the rewrite, as `receive` would print it.
3. The reader answers the same probes about the plain text. This is the baseline.
4. The reader answers them about the next message's rewrite. This is what guessing scores.
5. The reader answers them about the plain text under the dialect's prompt (the doc read). The rewrite's tokens are compared with this read, since the two prompts differ in the body alone.

Every call is a fresh context. The harness reads no mail and sends none.

## Running it

Runners are in `~/.config/dialect-gate/runners.json`, one entry per model:

```json
{"qwen":   {"kind": "openai", "model": "<model id>", "base_url": "http://127.0.0.1:<port>/v1", "metered": false},
 "claude": {"kind": "cmd", "model": "<name>", "argv": ["claude", "-p", "--output-format", "json"], "parse": "claude-json", "metered": false}}
```

- `openai` is an OpenAI-compatible server for a local model. `key_env` names an environment variable that holds its key, when it needs one.
- `cmd` is a command that takes the prompt on standard input and prints the answer: a subscription's own client. It runs in an empty directory, without the agent-deck, agent-mail and Claude job variables, and without the variables its `unset` list names (a trailing `*` takes every variable with that prefix). A client started from inside a session must not inherit that session's identity. `parse` is `text` (no token counts), `claude-json` (the events of `claude -p --output-format json`) or `codex-json` (the lines of `codex exec --json`).
- `timeout` is in seconds (600 by default). An `openai` entry may set `max_tokens`.
- Every entry must say `"metered": false`, and a base URL at `api.openai.com`, `api.anthropic.com` or `openrouter.ai` is refused. The gate makes no metered API call.
- A command never receives a variable named `..._API_KEY` or `..._AUTH_TOKEN`: with one, a subscription's client would bill a metered API instead. A `claude-json` reply counts only when the client's init event says `apiKeySource: none`. Codex prints no such field, so check `codex login status` says "Logged in using ChatGPT" before a run.
- A reply the gate cannot use is returned but not kept in the cache: a read with no answers, or a rewrite that is empty or lost a literal. A client that prints a login or quota message with status 0 is then asked again by the next run.

The entries used on hera for the pilot, observed with Claude Code 2.1.322 and codex-cli 0.167.0 on 2026-11-10:

```json
{"claude": {"kind": "cmd", "model": "claude-fable-5-2", "parse": "claude-json", "metered": false, "timeout": 300,
            "argv": ["claude", "-p", "--output-format", "json", "--no-session-persistence", "--tools", "",
                     "--system-prompt", "Follow the user's instructions exactly.", "--model", "fable", "--effort", "medium"],
            "unset": ["CLAUDECODE", "CLAUDE_PID", "CLAUDE_EFFORT", "CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_BRIDGE_SESSION_ID",
                      "CLAUDE_CODE_MESSAGING_SOCKET", "CLAUDE_CODE_MESSAGING_TOKEN", "CLAUDE_CODE_CHILD_SESSION",
                      "CLAUDE_CODE_SESSION_ATTENDED", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_CODE_EXECPATH", "CLAUDE_CODE_TMPDIR",
                      "CLAUDE_CODE_SUBAGENT_MODEL"]},
 "codex":  {"kind": "cmd", "model": "gpt-5.6-sol", "parse": "codex-json", "metered": false, "timeout": 300,
            "argv": ["codex", "exec", "--skip-git-repo-check", "--ephemeral", "--sandbox", "read-only", "--json", "-"],
            "unset": ["CLAUDE*"]}}
```

A headless Claude call reads about 7,700 input tokens of its own before the prompt, and a Codex call about 24,500; both are the same for a rewrite and for plain text, so they cancel in the comparison. Do not use `claude --bare`: it signs in with an API key only, which is a metered call.

```sh
dialect-gate run --dialect dialects/dense-1.md --sender claude --reader qwen --out ~/.cache/dialect-gate/pilot
dialect-gate report ~/.cache/dialect-gate/pilot
```

A run directory holds one corpus (`--seed`, `--count`; 30 messages is 240 probes) and any number of pairs. Finished calls are kept in `~/.cache/dialect-gate/calls.jsonl`, so a run that was interrupted repeats none of them when started again. Run local models one at a time. Five failed calls in a row to one runner stop the run and record nothing of it: a server that is down is not sent the rest of the corpus.

## Reading the report

| Column | Meaning |
|---|---|
| retention | Probes answered rightly about the rewrite |
| identifiers | The same, over the probes that ask for an identifier |
| action match | Messages where the reader names the same ask from the rewrite as from the plain text |
| guess | Retention on another message's rewrite; high means the probes can be answered without the mail |
| plain | Retention on the plain text |
| tokens, plain tokens | The reader's input and output tokens for the rewrites, and for the plain text under the same prompt. Messages the sender did not rewrite are left out of both |
| saving a message, noise | The mean saving per message, and twice its standard error. A client's own overhead differs from call to call (by hundreds of tokens for Codex), so a saving counts only when it is clear of the noise |
| bytes | The rewrites' size over the plain texts'. Exact for every client; reported, and decides nothing, since a byte is not a token |
| doc tokens, break-even | The document's own cost, which a reader pays once, and the number of messages after which the saving repays it |
| sender out | The sender's output tokens for the rewrites |

Verdicts:

- `admitted`: identifiers 100%, retention at least 99% over at least 200 probes, no rewrite that dropped a literal, and fewer tokens than plain, clear of the noise. Only messages the sender actually rewrote count toward the probes: plain text passed through unchanged proves nothing.
- `unresolved`: the accuracy passed, but the token saving is within the noise of the runner's counts. Never an admission.
- `refused`: one of those failed; the reasons say which.
- `unmeasured`: the accuracy passed, but a runner reported no token usage. Never an admission.
- `incomplete`: a call failed. Run the pair again; finished calls are reused.
- `invalid`: a control failed, so the cell says nothing about the dialect. Either the reader misread the plain text (below 95%) or guessing scored too well (above 40%).

`admissions.json` lists the admitted cells: sender model, reader model, dialect, hash, the messages counted, the token saving a message, the document's tokens and its break-even.

## Checks

`dialect-gate self-test` runs the built-in checks with scripted models; it reaches no real one.
