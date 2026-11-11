# free/1

A mail body in free/1 has no grammar. The sender writes whatever form it judges this reader will decode most exactly for the fewest tokens: any language or script, symbols, abbreviations, tables, fragments. A person need not be able to read it.

Rules that still hold:

- Literals. Text in backticks is verbatim: ids, hashes, paths, commands, numbers with units, quoted words. Never abbreviate, translate, reflow or paraphrase a literal, and copy it exactly when you answer.
- Every fact of the message survives: who must act, what was done, what was not done, what is unknown, and how the sender knows each fact (it ran it, read it, was told, inferred it, or guessed).
- Plain text only. The body is UTF-8 that survives the removal of control and bidirectional-override characters. No base64, no compression, no encryption and no private codebook: a third reader with this document alone must be able to decode the body.
- Header fields such as slug: and refs: stay as they are, above the body.
- A plain English line is always legal.

Reading: decode by meaning. Where a passage is ambiguous, say so instead of guessing.
