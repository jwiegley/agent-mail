# Dialect gate: the matrix of 2026-11-11

The second run of phase 0 of `docs/superpowers/specs/2026-11-10-agent-mail-dialects-design.md`, on hera between 07:33 and 09:35 UTC on 2026-11-11, after John allowed Claude calls and further use of the local server. It supersedes the pilot (`../2026-11-10-dialect-gate/REPORT.md`): every cell here ran on the corrected corpus (harness afb84bc; the cells that began after 09:04 UTC ran on 4cc8e25, whose changes touch only the timing of paired reads and the scoring). Corpus: synthetic, seed 1, 30 messages of about 440 bytes, 240 probes a cell. All sixteen cells were scored with 4cc8e25.

**One cell of sixteen is admitted: Codex writing `free/1` for Claude. What Codex wrote there is terse English.** `dense/1` is admitted for no pair, and it saved tokens for no pair.

## 1. The matrix

Right answers of 240, then the reader's token saving a message (positive is fewer tokens), then the rewrites' bytes over the plain texts'. A saving in brackets comes from Codex as reader, whose counts cannot be trusted (section 4).

| writer to reader | `dense/1` | `free/1` |
|---|---|---|
| Claude to Claude | 240, -6.5 ± 7.1, 0.88: unresolved | 240, -14.3 ± 11.3, 0.90: refused (costs more) |
| Claude to Codex | 240, [n/a], 0.88: unresolved | 239, [n/a], 0.90: refused (one identifier) |
| Claude to Qwen | 240, -3.7 ± 5.3, 0.88: unresolved | 240, -2.0 ± 6.2, 0.90: unresolved |
| Codex to Claude | 240, -35.6 ± 14.4, 1.10: refused (costs more) | **240, +8.1 ± 5.4, 0.83: admitted** |
| Codex to Codex | 240, [n/a], 1.10: unresolved | 240, [n/a], 0.83: unresolved |
| Codex to Qwen | 238, -29.6 ± 7.9, 1.10: refused | 237, +15.0 ± 1.9, 0.83: refused (accuracy) |
| Qwen to Claude | 236, -4.9 ± 20.9, 0.79: refused | 237, -40.4 ± 36.0, 0.77: refused |
| Qwen to Qwen | 233, +6.4 ± 5.8, 0.79: refused | 231, +7.2 ± 3.7, 0.77: refused |

- `matrix.json` has every field, and `trials.jsonl` with `meta.json` is the run itself: every rewrite and every answer of the 1,920 trials, so `dialect-gate report` on this directory rebuilds the matrix. The plain baseline is 236 to 238 of 240 for every reader, and guessing scores 4% to 7%.
- Fable 5.2 is "Claude" (`claude -p`, effort medium), gpt-5.6-sol is "Codex" (`codex exec`), Qwen3.8-27B runs on hera's oMLX.
- Codex to Claude was run twice, the second time with every read fresh and timed; it gave the same verdicts and nearly the same numbers (`free/1`: +7.6 ± 5.0, then +8.1 ± 5.4). The second run is the one in the table.

## 2. What it shows

1. **Accuracy follows the writer, not the reader.** Claude's rewrites were read without a miss by every reader in `dense/1`, and with one miss in 720 in `free/1`. Codex's were read without a miss by Claude and by Codex, and with two and three misses by Qwen. Qwen's rewrites lost answers with every reader: 3 to 9 of 240.
   - Qwen, the weakest model here, read Claude's `dense/1` perfectly. The dialect is not hard to read; it is hard for a weak model to write without losing something.
   - Most of Qwen's misses, as writer or reader, are one kind: a gate said to pass with no basis given becomes "the sender ran it". Qwen made the same mistake on two plain messages.
2. **`dense/1` saved tokens for no pair.** Where the counts can be trusted, it cost the reader the same or more: Claude's own `dense/1` -6.5 ± 7.1 and -3.7 ± 5.3 a message, Codex's -29.6 ± 7.9 and -35.6 ± 14.4. Claude's `dense/1` is 12% smaller in bytes and no smaller in tokens: backticks, operators and line breaks cost more tokens per byte than prose. Codex's is 10% larger in bytes.
3. **Given no grammar, all three models wrote terse English.** No other script, no invented symbols, no code: clipped sentences or labelled lines, with the odd arrow. A person reads all of it without help. The same message, as Codex and as Claude wrote it:

       `work/wrapper-guard-02` head → `d77c96c0`. I hold claim until `2026-11-19T23:15Z`.
       Test RPC deadline: `90 s`. `soak-test` not run.

       head `work/wrapper-guard-02` → `d77c96c0`
       claim: mine, until `2026-11-19T23:15Z`
       test RPC deadline = `90 s`
       `soak-test`: NOT run

4. **Only clipped sentences saved tokens, and not many.** Codex's `free/1` saved Claude 8 tokens a message and Qwen 15, of roughly 130 in a message. Claude's `free/1`, one labelled line a fact, cost Claude 14 more. The saving is in dropping words, and the cost is in adding structure.
5. **The admitted cell does not need a dialect.** It is English, so its reader needs no document. As measured, the document costs Claude 406 tokens, which the saving repays after 51 messages; without the document there is nothing to repay.

## 3. What did not run

| Cells | Why |
|---|---|
| Any cell with GLM-5.3-Flash | Stopped after 19 rewrites in 75 minutes: 5,000 to 8,000 thinking tokens and about three minutes a rewrite, some cut at the 8,000 cap. `enable_thinking: false` did not turn thinking off. A full cell would take about five hours of the shared server |
| Qwen to Codex, both dialects | Stopped: Codex slowed from about 10 s to over a minute a call, and Qwen had already failed as a writer with both other readers |
| A second seed, or longer messages | Not attempted |

The local server stayed up throughout.

## 4. Codex's token counts

Codex reports its input tokens with its own overhead included, and that overhead is not constant. Over this run it sat near 26,350 tokens, then 25,800, then 24,300 to 24,800, changing in steps as time passed. A message's body is about 130 tokens.

- Within one cell the steps make the noise ± 130 or more a message, so every Codex-read saving is unresolved.
- Across cells they made a false result. Claude to Codex `dense/1` paired fresh reads of the rewrites with plain reads kept from an hour before, when the overhead was 2,000 tokens higher, and came out "admitted" with a saving of 1,424 tokens a message. The harness now records when each call was made, makes a kept read again when it is more than fifteen minutes from its pair, and never admits a saving larger than the messages (4cc8e25). Rescored, that cell is unresolved.
- Claude's overhead is steady (the Codex to Claude repeat moved by half a token), and the local server's counts are exact.

## 5. What these numbers do not show

- One synthetic corpus, one seed, 30 short messages. A longer message gives a rewrite more to drop.
- The probes ask about facts the generator knows. They do not measure whether a receiver acts better on real mail, which is what the design was for.
- The epistemic tags were scored only as one probe in eight. Two models scored 240 of 240 without the tags as well as with them, so this corpus cannot show the tags helping.
- Three of the plain misses are one probe's wording: "How many checks ...?" draws `219` where `219 checks` is expected.
- Effort was medium for Claude and Codex's default for Codex; other settings were not tried.

## 6. Where this leaves the design

- **`dense/1` should not be built.** It is read well but saves nothing, a weak writer loses facts in it, and a strong writer does not need it.
- **`free/1` is not a dialect.** Left free, the models write terse English, and the best of it saves 6% to 11% of a short message's tokens.
- **The registry, the per-pair gate and the audit have nothing left to guard,** if the body stays English.
- What the evidence does support is small: a line or two in the mail skill asking for clipped sentences with literals in backticks, and a stated basis for every claim that a check passed. The second half is the one failure seen in plain English too.
- Capsules (context by reference) were not tested and do not depend on any of this.
