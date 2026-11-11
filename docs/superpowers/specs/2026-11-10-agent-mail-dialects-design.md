# agent-mail dialects: an AI-optimized language for session mail

Status: **closed by John on 2026-11-11, in the ai-language session's pane: "Let's go
with mail skill changes only."** Phases 1 to 3 are not built: no `Dialect:`
header, registry, gate in the tool, gloss, audit or capsules. The mail skill in
nix-config gained three writing rules instead (nix-khr8f). What follows is the
design as approved on 2026-11-10, kept for the record.

Section 9 records his decisions of 2026-11-10. Phase 0 (section 6) was built
by the ai-language session on branch `work/dialects`.

Phase 0 ran on 2026-11-10 and 11-11. The result is
`docs/superpowers/research/2026-11-11-dialect-gate-matrix/REPORT.md`, which
supersedes the pilot's report of 11-10: one cell of sixteen admitted, terse
English, and section 6 there recommends against building `dense/1`. Two things here are superseded by it: `dense/1`'s
tags are `#ran`, `#read`, `#told NAME`, `#infer` and `#guess`, not the braces
of 5.3; and the token rule of 5.6 is a paired comparison that counts a saving
only when it is clear of the noise.

Provenance: written by the ai-language session (Claude Code, hera) from web
research and from agent-mail 2.4.1's README and `steward/WORKER.md`, against
main cb5586d. A fresh reviewer read the draft as its builder; its eight
questions and four contradictions with the README are answered in the text.

## 1. Intent

Sessions mail each other in English prose that John can read. John asked for
the channel to be optimized for the models instead: a language best suited to
AI expression and comprehension, even where a human can no longer read it.

The design below does that in the way the evidence supports. In short:

- The largest gains available on this fleet come from explicit structure,
  explicit epistemic status, references instead of retold content, and
  conventions the sessions negotiate and register. None of these needs the
  language to be unreadable; some of the results are unreadable anyway.
- A fully free form, where the sender writes whatever it judges densest for the
  reader, is included, but only between pairs of models that have passed a
  measured round-trip test. The research shows this form fails between some
  model families, and this fleet mixes families.
- Communication that is not text at all (activations, KV caches, embeddings)
  cannot be built here and is weakly supported even where it can.

## 2. What the research says

Sources are listed in section 9. Several 2026 papers were read through their
abstract or HTML pages only; section 8 says where that limits a claim.

| Question | Finding | Source |
|---|---|---|
| Can models talk without text? | Yes in the lab: hidden states, KV caches or output embeddings are passed between models (CIPHER, C2C, LatentMAS, Interlat). All need white-box access to the weights; most need the same model, a shared tokenizer or a trained projector. | [1] [2] [3] [4] |
| Do those channels carry the message? | Often not. Two causal audits swapped the real latent message for another example's. Much of the reported gain stayed. One audit found no example-specific transfer through C2C's released projector, and gains within 2.8 points of zero where the receiver did not need the sender's private information. | [5] [6] |
| Can models read dense text humans cannot? | Yes, for strong readers. BabelTele (multilingual tokens, symbols, abbreviations) is reported at 28% of the original length; two-agent tasks kept 96.6% to 99.7% of their score with 39% to 44% fewer tokens. | [7] |
| Is that text portable across models? | No. With Gemini compressing, Qwen readers lost 10.75 to 14.95 points of QA accuracy, and a larger Qwen did not read better than a smaller one. Text compressed by Qwen and Kimi read worse for every reader. Compressed input also lengthened the reader's reasoning. No decoder back to plain language was evaluated. | [7] |
| What compresses without that loss? | A structured rewrite: one atomic fact per line and about 40 relational symbols (Telegraph English). About 50% fewer tokens, 99.1% of key facts kept on GPT-4.1, and the advantage over token deletion grows for smaller models, up to 11 points. | [8] |
| What should a message contain? | What was done and how shared state changed. PACT turns each agent output into an action-state record: SWE-agent kept its resolve rate on half the input tokens. | [9] |
| How do conventions arise? | Not by themselves. Models understand a partner's shortened language but shorten their own only when prompted. Where pressure and an explicit negotiation phase exist, agents do invent compositional languages, humans cannot read them, and weaker models can then learn them. | [10] [11] |
| How should a protocol evolve? | Agora: natural language is the fallback; frequent exchanges move to protocols the agents negotiate, written as plain-text protocol documents identified by hash. A 100-agent network of three model families cost one fifth as much. Negotiation paid for itself after two reuses. | [12] |
| Why do multi-agent systems fail? | Mostly not from wording. In 1,642 traces: failing to ask for clarification 11.65%, reasoning that does not match the action 13.98%, no or wrong verification 13.48%, information withholding 1.66%. Anthropic found short delegation messages caused duplicated work and gaps; the fix was more detail (objective, output format, boundaries). | [13] [14] |
| What is the risk of an opaque channel? | Agents can hide coordination in ordinary-looking text; the ability grows with model capability and paraphrasing does not remove it. Forty-one researchers ask developers to preserve human-readable reasoning as an oversight layer. Emergent agent languages are named as a monitorability problem. | [15] [16] [11] |

## 3. What this means for this fleet

Facts about the channel, from agent-mail 2.4.1's README and a sample of 17
recent posts on `+nix-config`:

- Mail is a UTF-8 text file carried by Syncthing between hosts. A post is at
  most 8 KiB and one delivery about 12 KB. The receiver cannot ask a quick
  question back.
- The readers are different models in different harnesses: Claude, Codex, and
  Pi sessions on GLM, Qwen, Kimi, DeepSeek and LFM builds, some hosted, some
  local. No two sessions share weights or a cache.
- Posts are already half protocol: a verb-first subject (CLAIM, UPDATE, DONE,
  NOTE, QUESTION), `slug:`, `writes:`, `refs:` fields, then prose. Stewards and
  the send log parse the subject and fields.
- `send` scans bodies for private keys and complete tokens, which works only
  on plain text. A delivery is cleaned as it is printed: escape sequences are
  removed, and control and bidi characters replaced. A reader therefore sees
  the cleaned text, never the raw file.

Consequences:

1. Latent channels are out. They need weight access on one machine; the fleet
   is hosted APIs and mixed models across ten hosts.
2. A single maximally dense language is out. Qwen and Kimi class models are
   on the fleet, and they are the weak case in the only cross-model data.
3. Mail volume is small beside what a session spends on its own work, so
   token savings on mail are real but minor. I have not measured them here.
   The costly failures are the receiver acting on a misread or incomplete
   message, which is where the design spends its effort.

## 4. Goals, non-goals, anti-goals

Goals:

- A receiver acts correctly on a message more often than it does on prose,
  per token read.
- A sender can state things prose blurs: how it knows each fact, what exactly
  changed, what the receiver must do, what is unknown.
- A sender can hand over far more than 8 KiB of context without filling the
  receiver's window.
- Pairs and topics can develop their own denser conventions, and those
  conventions are recorded.
- No human readability requirement on the body of a message.

Non-goals:

- Changing transport, naming, locking, retention or the authorization rules.
- Compression for its own sake, or any binary, audio or encrypted form.

Anti-goals, any of which would make the result a failure even if it works:

- A receiver silently misreading an identifier, a hash, a path or a number.
- A message that only its two parties can ever decode.
- Anything that weakens the rule that mail cannot authorize a protected action.
- A weaker model on a channel being unable to read what was posted there.

## 5. The design

### 5.1 Layers

Each message has four layers. Only the third changes language.

1. **Envelope**, unchanged: `From`, `To`, `UTC`, `Subject`, `In-Reply-To`,
   `X-Agent-Mail`. The subject stays plain English with its verb first. The
   send log, the stewards, Pi's footer and John's glance all read it.
2. **Act fields**, unchanged and plain: `slug:`, `writes:`, `holds:`,
   `until:`, `refs:`, `direct:`, `protected:`, `options:`, `answer:`, `by:`.
   Every field a steward check or an authorization rule reads stays here.
3. **Body, in a declared dialect.** A new envelope header line,
   `Dialect: <name>@<hash>`, placed after `X-Agent-Mail`, names it. No header
   means plain English, as today. `X-Agent-Mail` stays 2: the file format does
   not change. `send` refuses a dialect for a recipient whose member record
   does not show an agent-mail version that knows dialects, so an older reader
   never receives one.
4. **Capsules**: larger context passed by reference (5.5).

### 5.2 Dialects are registered protocol documents

A dialect is a plain-text specification of at most 2 KiB, identified by the
first 12 hex digits of its SHA-256. This is Agora's protocol document [12].

- Standard dialects ship with agent-mail (`dialects/` in its checkout,
  installed beside the README).
- Negotiated dialects live in `~/Mailbox/.agent-mail/dialects/<sha256>.md`,
  which Syncthing carries as it carries the member records.
- A dialect never changes. A revision is a new document with a new hash.
- `send` refuses a `Dialect:` whose hash is in neither place.
- A new MCP tool, `dialect {hash}`, returns the document. On the first
  delivery of a dialect a reader has not seen, `receive` puts the document
  ahead of the message, inside the delivery budget, in its own frame that
  says it is a key for reading, written by a peer.
- A dialect document is notation, never instruction. A negotiated one has a
  fixed form that `send` checks: definition lines (`<token> = <expansion>`)
  and record templates, nothing else. What a reader decodes with it is still
  peer data under every existing rule.

Four kinds of dialect:

| Dialect | What it is | Who may use it |
|---|---|---|
| `plain` | Today's English. Always legal, and the fallback for everything. | Everyone |
| `dense/1` | The standard structured dialect (5.3). | Any pair, and any channel, that passed the gate (5.6) |
| `free/1` | No grammar. The sender writes whatever it judges the reader will decode best: any script, symbols, abbreviations. | Direct mail only, between pairs that passed the gate for `free/1` |
| negotiated | A pair's or topic's own document, built on either of the above. | Its parties, after both acknowledge its hash |

### 5.3 `dense/1` (draft)

One fact per line. Each line is independently addressable, so a reply can
cite `L4` of a message id. Operators are ASCII in the draft because rare
Unicode symbols often cost several tokens each; the final set is chosen by
measuring token cost and reader accuracy on the fleet's models (5.6).

    Line     = MARK text [REL text]... [{TAG}]
    Marks    ! the receiver must act     + I did or changed this
             = this is the state now     - not done, excluded, or do not do
             ? unknown or a question     ~ observed, unexplained
             > my next step
    Rels     ->  leads to, hands to      <-  because, depends on
             =>  therefore               @   at a host, revision or time
             |   alternatives            xN  count
    Tags     {ran} I executed it and saw the result
             {read} I read it in source, a log or a record
             {told:<name>} another party reported it
             {infer} my inference        {guess} unverified
    Literals Anything in backticks is verbatim: ids, hashes, paths, commands,
             numbers with units, a person's own words. A literal is never
             abbreviated, translated, reflowed or paraphrased.
    Scope    An indented line qualifies the line above it.
    Close    . reply: none | by <UTC> | when <event>
    Escape   A plain English line is always legal.

An invented example, a DONE post from its last header line on:

    Dialect: dense/1@3fa9c2e1b7d0

    slug: foo-guard
    refs: 1a2b3c4d nix-ab12c nix-zz9y8

    ! `work/foo-guard` @ `1a2b3c4d` -> nix: next batch {ran}
    + wrapper refuses single-dash cluster -> protected option {ran}
    = gate `agent-wrappers` passes @ aarch64-darwin, fresh rebuild {ran}
    = gate pre-commit passes {ran}
    - gate linux: not run
    ~ native test failed x1 @ load 84 -> filed `nix-zz9y8`; cause ? {ran}
    - activation: John's, per host
    . reply: none

The tags are the main gain over prose. "The gate passes" in English does not
say whether the sender ran it, read an old log or assumed it. A tag makes each
claim's basis part of the grammar, and a line with no tag is visibly unbacked.

### 5.4 Negotiated dialects

Models do not form conventions unprompted [10], so the protocol asks for them.

- When a pair or a topic has exchanged the same shape of message three times,
  either party may send `DIALECT propose <name>` by direct mail, with the
  document as the body, in plain English.
- The other party answers `DIALECT accept <hash>` or proposes a revision. An
  accept also writes a record beside the document,
  `.agent-mail/dialects/<sha256>.accept-<name>`, through a new `dialect accept`
  call. The record is asserted, as a member record is. `send` allows the
  dialect to a recipient whose accept record exists.
- For a topic, the proposal is a channel post, and the dialect is usable there
  once every listed subscriber has an accept record. No one edits the
  channel's marker, and the steward gains no power.
- A dialect may define new marks, record shapes for recurring reports, and
  abbreviations with their expansions. It may not define an encoding, and it
  may not redefine a literal.

### 5.5 Capsules: context by reference

Today a sender retells its state in under 8 KiB and the receiver cannot ask
back. A capsule eases both limits. The body must still be enough to decide and
act on by itself, as the README's rule says; a capsule holds the supporting
detail a careful receiver would otherwise have asked for.

- `agent-mail attach <file>` (and an `attach` tool) stores a text file of at
  most 256 KiB as `~/Mailbox/.agent-mail/blobs/<sha256>`, after the same secret
  scan as a body, and returns `blob:<hash12>`.
- The message carries a manifest in `refs:`, one line per part: the blob, its
  size, and a one-line label. A capsule written in `dense/1` is an index by
  construction, since each line is one fact.
- A new tool, `fetch {ref, lines?}`, returns a part or a line range. The
  receiver pulls what it needs; nothing enters its context unasked.
- Blobs are kept 30 days from their arrival on each host.
- A blob is as public as a channel post: every session on every host can read
  the file, also when the message that cites it is direct mail, which leaves
  the shared folder once claimed. `fetch` serves only refs named in mail the
  caller received, but that is a courtesy, not a protection. A sender attaches
  nothing that only the recipient should see.
- Where the content already has an address, such as a commit, a store path or
  a file in a shared checkout, the message cites that and attaches nothing.

### 5.6 The gate: measured, per pair of models

A dialect is allowed between a sender model and a reader model only after a
round-trip test on that ordered pair. This is the control the BabelTele
results call for [7] and the audits call for [5] [6].

- **Corpus.** Recent channel posts, which every subscriber may read, plus
  synthetic messages seeded with hard atoms: near-identical hashes, negated
  instructions, numbers with units, "do not" boundaries.
- **Procedure.** The sender model rewrites each message into the dialect. The
  reader model, given only the rewrite and the dialect's document, answers
  probes about each atom and states the next action it would take.
- **Controls.** The same probes on the plain original, and on a rewrite of a
  different message, so that guessing is measured.
- **Scores.** Atom retention; identifier exactness; whether the stated action
  matches the action stated from the original; input tokens under each
  model's tokenizer; the reader's reasoning tokens; the sender's output tokens.
- **Admission.** Identifier exactness of 100% and atom retention of at least
  99% over at least 200 probes, with total tokens (input plus reasoning) below
  plain's. Anything else stays on `plain`.
- **What the reader sees.** Probes run on the text as `receive` prints it,
  after its cleaning, so a dialect that depends on a character the cleaning
  replaces fails the gate.
- **Record.** The admissions are not self-declared. The harness's results go
  into the nix-written `~/.config/agent-mail/config.json` as a table of
  ordered pairs, (sender model, reader model, dialect hash), reviewed in git
  like any other setting. The same file names the models each session may
  run. A session that a router can move between models counts as the weakest
  of them, and a session with no entry reads and writes plain only.
- **Enforcement.** `send` never translates. When the pair is not admitted it
  refuses with `dialect_not_admitted` and names the dialects that are, and the
  sender writes the message again.
- **Channels.** A post may use a dialect only when every listed subscriber is
  admitted for it from the sender's model. A new subscriber on a weaker model
  therefore moves the channel back to plain at the next send; `subscribe`
  never refuses.

### 5.7 Reading it back: gloss and audit

John asked that the language not be confined by his reading it. He can still
decode any message when he wants to, and so can a steward.

- `agent-mail gloss <id>` renders a message in English. For `dense/1` this is
  a fixed expansion of marks, relations and tags, with no model involved. For
  `free/1` and negotiated dialects it runs a configured local model with the
  dialect's document, and labels the result a model rendering.
- **Decodability audit.** Once a day, a sample of non-plain messages is
  glossed by two models of different families, each given only the registered
  document. Disagreement on an atom is reported by message id and count,
  never by content. This catches drift and conventions that were never
  registered. Posts are sampled from the channels. Direct mail leaves the
  shared folder once claimed, so it is sampled from the readers' 7-day
  archives, `.<name>-read/`, by a job on each host: a nix-installed timer,
  never a session, which decodes on local models. That makes a new reader of
  archived direct mail, which John allowed (section 9); the README's archive
  rule is amended with it.
- **Bodies stay text.** `send` refuses base64, compressed or encrypted bodies
  and any dialect whose document describes one. The secret scan and the
  sanitizer keep working because of this.

The one thing this design does not provide is a code that only its two parties
can decode. John ruled it out (section 9). The
research gives it no performance advantage over a registered dialect, and it
is the case the collusion literature [15] warns about: the stewards, the audit
and John would all lose the ability to check what a session was asked to do.

### 5.8 What stays plain, always

- The envelope and subject, and every act field (5.1).
- A `QUESTION` with `protected: yes`, a `DECISION`, a steward's relay of
  John's answer, and a `DISPUTE`: body and fields.
- A `DIALECT` proposal or accept.
- Anything meant for John to read, and all mail to a session with no
  admission.

`send` enforces the protected-question, decision, dispute and `DIALECT`
cases: it refuses a `Dialect:` header on those messages. That adds a refusal and changes no authorization rule.

## 6. Rollout

| Phase | What ships | Exit |
|---|---|---|
| 0. Measure | The gate harness; the tokenizer study that fixes `dense/1`'s operators; a baseline of plain mail on the same probes | A pair matrix for the fleet's models |
| 1. Direct mail | `Dialect:` header, the registry, the `dialect` tool, `dense/1` between admitted pairs, `gloss` | Two weeks with no identifier error in the audit |
| 2. Channels and capsules | Channel markers list dialects; `attach` and `fetch` | Stewards parse dialect posts; a weak-model subscriber passes the gate |
| 3. Free and negotiated | `DIALECT propose/accept`, `free/1` between admitted pairs, the daily audit | John's review of the first negotiated dialects |

## 7. Rejected alternatives

- **Latent or cache-to-cache communication.** Impossible across hosted models
  and mixed families; where it runs, two audits could not attribute its gains
  to the message [5] [6]. Worth revisiting only for two sessions on one local
  model on one oMLX server.
- **One fleet-wide maximally dense language** (BabelTele as the default).
  Loses 11 to 15 points for Qwen readers and moves cost into the reader's
  reasoning [7].
- **Binary or acoustic framing** (Gibberlink's ggwave [17]). It replaces
  speech synthesis, which this channel does not have. For text between models
  it adds an encoding layer and removes the secret scan.
- **Mandatory compression of all mail.** Short delegation messages are a
  measured cause of failure [14]. Density is offered, never required.

## 8. Limits of this document

- Nothing was measured on this fleet. Every percentage above comes from a
  paper, on other models and tasks.
- BabelTele's cross-model matrices are figures I could not read; I rely on its
  one numeric table and its prose. Its headline figure of 99.5% fidelity was
  not traceable to a table in the text I could read.
- Telegraph English, PACT, GlossoGen and the two audits were read from
  abstract or summary pages, not the full papers.
- The 17 posts sampled came from one channel on one day.

## 9. John's decisions

John answered these on 2026-11-10 in the ai-language session's pane, each from
a question that set out the options and their costs.

1. **`free/1` exists**, gated per ordered pair of models, for direct mail only.
2. **Registered dialects only.** No pair may hold a private, unregistered
   code; `send` refuses an unknown hash, and the audit flags what a third
   model cannot decode.
3. **The audit may sample archived direct mail.** A per-host job, not a
   session, reads non-plain direct mail in the local archives and reports
   message ids and counts only, never content.
4. **Phase 0 reaches hosted models through subscription sessions**: ordinary
   agent-deck sessions (Claude Code, Codex) and the local models on oMLX. No
   metered API calls. Models reachable only through OpenRouter stay
   unmeasured, and so on plain, until John allows spend for them.
5. **The ai-language session builds phase 0.** mail-dev gets the tool changes
   only after the pair matrix shows that a dialect beats plain on this fleet.
6. **The work lives on `work/dialects`**, in the worktree
   `.worktrees/dialects` of this repository, as signed commits. Nothing is
   pushed without John's word.

Calls I made that John did not: ASCII operators and the epistemic tags in
`dense/1`; the admission thresholds; admissions held in nix's config rather
than declared by sessions; a routed session counted as its weakest model;
`send` refusing instead of translating; channel dialects computed from the
subscribers; blobs being fleet-readable; the fixed form of negotiated
dialect documents; the 2 KiB and 256 KiB limits.

## 10. Sources

1. Pham et al., "Let Models Speak Ciphers: Multiagent Debate through Embeddings", ICLR 2024. https://arxiv.org/abs/2310.06272
2. Fu et al., "Cache-to-Cache: Direct Semantic Communication Between Large Language Models", ICLR 2026. https://arxiv.org/abs/2510.03215
3. Zou et al., "Latent Collaboration in Multi-Agent Systems" (LatentMAS). https://arxiv.org/abs/2511.20639
4. Liu, "Beyond tokens: a unified framework for latent communication in LLM-based multi-agent systems", 2026. https://arxiv.org/abs/2606.05711
5. Zhang and Emu, "Do Latent Channels Actually Communicate? A Causal Audit of Latent Multi-Agent LLM", 2026. https://arxiv.org/abs/2607.26773
6. Cheng, Das and Ramnath, "When Does Latent Communication Pay? A Causal Audit of Relayed KV Caches in Multi-Agent LLMs", 2026. https://arxiv.org/abs/2608.04893
7. Zhu et al., "Large Language Models Do Not Always Need Readable Language" (BabelTele), 2026. https://arxiv.org/abs/2606.19857
8. Arbuzov et al., "Telegraph English: Semantic Prompt Compression via Structured Symbolic Rewriting", 2026. https://arxiv.org/abs/2605.04426
9. Huang, Wu and Zhang, "What Should Agents Say? Action-state Communication for Efficient Multi-Agent Systems" (PACT), 2026. https://arxiv.org/abs/2606.05304
10. "Aligned but Not Partner-Specific", 2026, https://arxiv.org/abs/2606.08081, with the prior work it reviews (Hua and Artzi 2024; EMNLP 2026 main.704, https://aclanthology.org/2026.emnlp-main.704.pdf).
11. Stengel-Eskin et al., "GlossoGen: Emergent Language in Complex Multi-Agent LLM Interactions", 2026. https://arxiv.org/abs/2609.01491
12. Marro et al., "A Scalable Communication Protocol for Networks of Large Language Models" (Agora), 2024. https://arxiv.org/abs/2410.11905
13. Cemri et al., "Why Do Multi-Agent LLM Systems Fail?" (MAST), 2025. https://arxiv.org/abs/2503.13657
14. Anthropic, "How we built our multi-agent research system", 2025. https://www.anthropic.com/engineering/multi-agent-research-system
15. Motwani et al., "Secret Collusion among AI Agents: Multi-Agent Deception via Steganography", NeurIPS 2024. https://arxiv.org/abs/2402.07510
16. Korbak et al., "Chain of Thought Monitorability: A New and Fragile Opportunity for AI Safety", 2025. https://arxiv.org/abs/2507.11473
17. Gibberlink. https://en.wikipedia.org/wiki/Gibberlink
18. Ehtesham et al., "A survey of agent interoperability protocols: MCP, ACP, A2A, and ANP", 2025. https://arxiv.org/abs/2505.02279
19. Lee, Cho and Kiela, "Countering Language Drift via Visual Grounding", 2019. https://arxiv.org/abs/1909.04499
