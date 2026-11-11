# Dialect gate: the pilot of 2026-11-10

Phase 0 of `docs/superpowers/specs/2026-11-10-agent-mail-dialects-design.md`, run on hera by the ai-language session between 00:48 and 02:50 UTC on 2026-11-11 (16:48 to 18:50 PST on 11-10). Corpus: synthetic, seed 1, 30 messages, 240 probes a cell.

**No dialect is admitted for any pair.** Three cells of the planned sixteen finished, and none of the three was run on the corpus as it now stands: the pilot kept finding defects in the harness, and each fix changed the corpus or the scoring. Read the numbers as a first look, not as a result.

## 1. The cells that finished

| sender to reader | dialect | harness | retention | identifiers | guess | plain | token saving a message | bytes | verdict |
|---|---|---|---|---|---|---|---|---|---|
| gpt-5.6-sol to itself (Codex) | free/1@50597c7d44ba | d70a697 | 240/240 | 120/120 | 4.2% | 239/240 | +84 ± 150 | 0.85 | unresolved |
| gpt-5.6-sol to itself (Codex) | dense/1@c5659bff6904 | d70a697 | 238/240 | 118/120 | 4.6% | 239/240 | -66 ± 107 | 1.09 | refused |
| Qwen3.8-27B to itself (oMLX) | dense/1@c5659bff6904 | b137f2e | 227/240 | 112/120 | 7.5% | 238/240 | not comparable | 0.77 | refused |

- `matrix-codex.json` holds the two Codex cells in full. `matrix-local.json` holds the Qwen cell and the seven local cells that failed; it was rescored after the token rule changed, so its token fields are empty.
- Bytes is the rewrites' size over the plain texts'. The saving is in the reader's tokens, with twice its standard error.
- The Codex cells were first run on the earlier corpus, where both scored 240/240. That run is superseded: half of its identifier probes could be answered from the `refs:` line (section 6).
- The Qwen cell was run on that earlier corpus and could not be rerun (section 5).

## 2. What the cells show

1. **Given no grammar at all, Codex wrote terse English, and read it without a wrong answer.** Its `free/1` rewrites are 15% smaller in bytes. They hold no other script, no invented symbols and no code: clipped sentences a person reads without help.
2. **`dense/1` made Codex's mail larger, not smaller.** Its rewrites are 9% bigger than the plain text in bytes; it repeated the branch name on most lines.
3. **Both `dense/1` cells lost identifiers by confusing one with another.** In every wrong identifier answer, the right identifier was in the rewrite and the reader gave a different one from the same message.
   - Codex's two misses are one message. The plain text said "I filed `nix-4s1aw` for it ... The issue for it is `nix-w6r4m`", and the sender's rewrite bound the second "it" to the failing test. The plain reader answered both questions correctly. The dangling "it" is a defect of the corpus, corrected after this run, so this refusal is not clean evidence against `dense/1`. It does show the mechanism: one fact per line makes the sender resolve every reference, and a wrong resolution then reads as a plain statement.
   - Qwen got 13 of 240 wrong on its own rewrites against 2 of 240 on plain: eight identifiers, four on how the sender knew a gate passed, one on the sender's ask. Its corpus had the same dangling "it", so some of the eight may share that cause.
4. **No token saving is shown for either dialect.** Codex's client reports input tokens that differ by a few hundred from call to call, and a rewrite moves a message by tens of tokens at most, so both Codex savings are inside the noise. For Qwen, whose counts are exact, the run's first scoring (by a method since replaced, and not in the matrix file) put the reader's input at 18,647 tokens for the rewrites against 18,892 for plain, 1.3% less, from rewrites 23% smaller in bytes: backticks and operators cost more tokens per byte than prose.
5. **The plain baseline is nearly perfect and guessing scores about 5%.** Codex's one plain miss in 240 probes, and one of Qwen's two, was a number given without its unit (`219` for `219 checks`).

## 3. Operator cost

`opcost-*.tsv` and `tagcost-*.tsv` are the tool's outputs for Qwen and GLM, which agree on every row. No mark or relation of `dense/1` costs more tokens than its English word, and the Unicode arrows are no cheaper than the ASCII ones. The brace tags of the first draft did cost more (`{told:NAME}` four tokens over its words, `{guess}` one), so the document uses `#ran`, `#read`, `#told NAME`, `#infer` and `#guess`, and its hash moved from f3c64aa42bee to c5659bff6904. Claude's and Codex's tokenizers were not measured.

## 4. What did not run

| Cells | Why |
|---|---|
| Every cell with Claude | John held Claude calls: the one observed call reported `overageInUse: true`, and whether further calls would draw paid overage is his to check |
| glm to glm, qwen to glm, glm to qwen (both dialects); qwen to qwen `free/1` | The local server went down during glm to glm `dense/1` (section 5); nothing was sent to it afterwards |
| Codex with a local model, either direction | Needs the local server |
| Any cell on the corpus as it now stands | The last corpus fix came after the last run |

GLM would not have finished in any case. On a 650-token rewrite prompt it thought to the 6,000-token cap in call after call (`finish_reason=length`, 130 to 180 s each), and 9 rewrites came back with no answer. A GLM cell needs thinking turned off or a far higher cap, and hours of the shared server.

## 5. The local server's crash

At 01:32:15 UTC `omlx-server` on hera logged `[METAL] Command buffer execution failed: Ignored (for causing prior/excessive GPU errors)`, exited with EX_SOFTWARE, and was restarted by launchd by 01:32:41 (`runs = 2`). It has answered since.

- In flight from this run: GLM rewrites, one at a time, about 650 prompt tokens each with `max_tokens` 6000. The last one finished at 01:32:13.
- Other clients were on the server in the same minutes, by its own log: a GLM session with a 133,000-token prompt, and Qwen requests.
- The cause is not established. This run's requests were small and serial, and they were the ones running when it happened.
- After the fault the harness sent 17 more requests within a second, each answered 500, and then marked every later local call unreachable. That was a defect of the harness, fixed in e33e216.
- Sessions with long GLM contexts will have re-read them cold after the restart.

## 6. Defects the pilot and the review found in the harness

All are fixed, each with a check that failed first.

| Defect | Found by | Fix |
|---|---|---|
| "reports that" in plain text was read as a written record | First Qwen run | 9dde1bc |
| "Answer with the exact text" drew a quoted phrase, not the identifier | First Qwen run | 9dde1bc |
| The Claude client prints an array of events; a nested client inherits the parent session's identity | One observed call | 9dde1bc |
| The harness kept calling a server that was down | The crash | e33e216 |
| One doc read multiplied over 30 messages turned a noisy client's counts into a token verdict | First Codex cell | 259fa44 |
| Plain text passed through unchanged counted toward the 200 probes: two rewritten messages could admit a pair | Review | d70a697 |
| Half the identifier probes were answerable from the `refs:` line a rewrite keeps | Review | d70a697 |
| Sentences with no probe could be deleted for a token saving | Review | d70a697 |
| An inherited `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` would have made a client bill a metered API | Review | d70a697 |
| A login or quota message printed with status 0 became a permanent cached answer | Review | d70a697 |
| The cache key lacked how a runner is reached; `opcost` had no five-failure stop; a trailing dot defeated the metered-host guard | Review | d70a697 |
| "The issue for it is ..." could point at the sentence before it | Final Codex run | the commit that carries this report |

## 7. What these numbers do not show

- One synthetic corpus, one seed, 30 short messages (about 440 bytes; real posts run 0.5 to 2 KB). A longer message gives a rewrite more to save.
- Three cells, each a model paired with itself. No pair of different families finished, and that is the case the design's gate exists for.
- Nothing about Claude, which sends most of the fleet's mail.
- The probes ask about facts the generator knows. They do not measure whether a receiver acts better on real mail.
- About half of the choice probes always expect the negative or unknown answer (not run, must not, unknown), and none expects the opposite, so confusion caused by `dense/1`'s overloaded `-` mark is unmeasured.

## 8. Where this leaves the design

The evidence so far is against building phase 1 as designed, and it is thin:

- The strong model measured needs no dialect to be terse: free to write anything, it wrote clipped English, which reads perfectly and is the only form that got smaller.
- `dense/1` has not passed for any pair, and it grew Codex's mail.
- No token saving is shown for either dialect.
- The epistemic tags, the part of `dense/1` argued to matter most, were not what failed: the misses were identifiers bound to the wrong role.

What would change the picture: the Claude cells, a pair of different families, and longer messages, all on the corrected corpus. Those need John's word on the Claude account and on further use of the local server.
