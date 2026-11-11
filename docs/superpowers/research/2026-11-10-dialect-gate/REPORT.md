# Dialect gate: the pilot of 2026-11-10

Phase 0 of `docs/superpowers/specs/2026-11-10-agent-mail-dialects-design.md`. Run on hera by the ai-language session between 00:48 and 01:54 UTC on 2026-11-11 (16:48 to 17:54 PST on 11-10), with `dialects/dialect-gate` as of commit 259fa44 and the byte ratio added after it. Corpus: synthetic, seed 1, 30 messages, 240 probes a cell.

**No dialect is admitted for any pair.** Three cells of the planned sixteen finished. One model server crashed during the run; section 5 says what is known.

## 1. The cells that finished

| sender | reader | dialect | retention | identifiers | action match | guess | plain | token saving a message | bytes | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| gpt-5.6-sol (Codex) | gpt-5.6-sol | dense/1@c5659bff6904 | 240/240 | 120/120 | 30/30 | 5.4% | 239/240 | +80 ± 143 | 1.06 | unresolved |
| gpt-5.6-sol (Codex) | gpt-5.6-sol | free/1@50597c7d44ba | 240/240 | 120/120 | 30/30 | 5.8% | 239/240 | -4 ± 118 | 0.84 | unresolved |
| Qwen3.8-27B (oMLX) | Qwen3.8-27B | dense/1@c5659bff6904 | 227/240 (94.58%) | 112/120 (93.33%) | 29/30 | 7.5% | 238/240 | not comparable (below) | 0.77 | refused |

`matrix-codex.json` and `matrix-local.json` hold every field. Bytes is the rewrites' size over the plain texts'.

## 2. What the cells show

1. **Codex reads and writes both dialects without a single wrong answer.** Its one miss in 480 plain reads was `154` for `154 checks`: the unit dropped, in plain English.
2. **Qwen does not pass `dense/1`.** It got 13 of 240 probes wrong on its own rewrites, against 2 of 240 on the plain text.
   - Eight were identifiers. In all eight the right identifier was in the rewrite; the reader gave another one from the same message (the issue that records a failing test for the issue that tracks the work, one of two near-identical hashes for the other). The rewrite kept the literals and lost which was which.
   - Four were how the sender knew a gate passed, and one was the sender's ask.
   - This is the pattern the BabelTele paper reports for Qwen readers, here on a far milder dialect.
3. **Nothing shows that `dense/1` saves tokens.**
   - Qwen's rewrites were 23% smaller in bytes, but its reader input fell only from 18,892 to 18,647 tokens over 30 messages (1.3%; exact counts from the local server, by the single-doc-read method the harness used at the time). Backticks and operators cost more tokens per byte than prose.
   - Codex's `dense/1` rewrites were 6% larger than the plain text in bytes. It repeated the branch name on most lines.
   - Codex's token counts cannot settle it either way: the client's own input varies by about 170 to 200 tokens from call to call, and the difference being looked for is a few tokens a message.
4. **Given no grammar at all, Codex wrote terse English.** Its `free/1` rewrites were 16% smaller in bytes and read perfectly. They contain no other script, no invented symbols and no code: clipped sentences, `key=value` pairs and semicolons. A person reads them without help.
5. **The plain baseline is nearly perfect** (238 or 239 of 240), and guessing scores 5% to 8%, so the corpus and probes measure what they should for these two readers.

## 3. Operator cost

`opcost.tsv` and `tagcost.tsv`, on Qwen and GLM, which agree on every row. No mark or relation of `dense/1` costs more tokens than its English word, and the Unicode arrows are no cheaper than the ASCII ones. The brace tags of the first draft did cost more (`{told:NAME}` four tokens over its words, `{guess}` one), so the document now uses `#ran`, `#read`, `#told NAME`, `#infer` and `#guess`, and its hash moved from f3c64aa42bee to c5659bff6904. Claude's and Codex's tokenizers were not measured.

## 4. What did not run

| Cells | Why |
|---|---|
| Every cell with Claude | John held Claude calls: one observed call reported `overageInUse: true`, and whether further calls would draw paid overage is his to check |
| glm to glm, qwen to glm, glm to qwen (both dialects); qwen to qwen `free/1` | The local server went down during glm to glm `dense/1` (section 5); no request was sent to it afterwards |
| Codex with a local model (both directions) | Needs the local server |
| Operator cost on Claude and Codex | Claude held; Codex's counts are too noisy for a 40-line measurement |

GLM would not have finished in any case. On a 650-token rewrite prompt it thought to the 6,000-token cap in call after call (`finish_reason=length`, 130 to 180 s each) and returned no answer in 9 of the calls that completed. A GLM cell needs thinking turned off or a far higher cap, and hours of the shared server.

## 5. The local server's crash

At 01:32:15 UTC `omlx-server` on hera logged `[METAL] Command buffer execution failed: Ignored (for causing prior/excessive GPU errors)`, exited with EX_SOFTWARE, and was restarted by launchd by 01:32:41 (`runs = 2`). It has answered since.

- In flight from this run at that moment: GLM rewrites, one at a time, about 650 prompt tokens each with `max_tokens` 6000. The last one finished at 01:32:13.
- Other clients were using the server in the same minutes (a GLM session with a 133,000-token prompt, and Qwen requests), by its own log.
- The cause is not established. The run's requests were small and serial, and they were the ones running when it happened.
- After the fault the harness sent 17 more requests within a second, each answered 500, and then marked every later local call unreachable. That was a defect of the harness, fixed in e33e216: five failed calls in a row to one runner now end the run.
- Sessions with long GLM contexts will have re-read them cold after the restart.

## 6. Defects the pilot found in the harness, all fixed

| Defect | Fix |
|---|---|
| "reports that" in a plain message was read as a written record, a wrong answer on plain English | The told phrasing says "told me" (9dde1bc) |
| "Answer with the exact text from the mail" drew a quoted phrase instead of the identifier | The instruction asks for the one identifier or value alone (9dde1bc) |
| The Claude client prints an array of events, not one object; a nested client inherits the parent session's identity variables | Parser fixed to the observed output; a runner entry can name variables to remove (9dde1bc) |
| The harness kept calling a server that was down | Stop after five failed calls in a row (e33e216) |
| A reply cut off inside thinking was reported as "bad response" | It is "cut at max_tokens" (e33e216) |
| One doc read, multiplied over 30 messages, turned a noisy client's counts into a token verdict | A doc read per message, a paired comparison, and the verdict `unresolved` when the saving is inside twice its standard error (259fa44) |

## 7. What these numbers do not show

- One synthetic corpus, one seed, 30 short messages (441 bytes on average; real posts run 0.5 to 2 KB). A longer message gives a rewrite more to save.
- Three cells. No pair of different model families finished, and that is the case the design's gate exists for.
- Nothing about Claude, which sends most of the fleet's mail.
- The probes ask about facts the corpus generator knows. They do not measure whether a receiver acts better on real mail.
- Qwen's token figures come from the method that was replaced; the cell is refused on accuracy either way.

## 8. Where this leaves the design

The evidence so far is against building phase 1 as designed, and it is thin:

- The one weak reader measured fails `dense/1`, as the research predicted for denser forms.
- The one strong model measured needs no dialect to be terse, and reads terse English perfectly.
- No token saving is shown for `dense/1`.

What would change that picture: the Claude cells, a cross-family pair, and a corpus of longer messages. Those need John's word on the Claude account and on further use of the local server.
