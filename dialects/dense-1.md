# dense/1

A mail body in dense/1 is a list of facts, one per line. Each line can be read alone.

Line: MARK text [REL text]... [#TAG]

Marks, the first character of a line:
! the receiver must act
+ the sender did or changed this
= this is the state now
- not done, excluded, or do not do
? unknown, or a question
~ observed, not explained
> the sender's next step

Relations, inside a line:
->  leads to, or hands to
<-  because of, or depends on
=>  therefore
@   at a host, revision or time
|   alternatives
xN  N times

Tags, at the end of a line, say how the sender knows the fact:
#ran        it executed this and saw the result
#read       it read this in source, a log or a record
#told NAME  NAME told it so
#infer      its own inference
#guess      unverified
A line with no tag says nothing about its basis.

Literals: text in backticks is verbatim: ids, hashes, paths, commands, numbers with units, quoted words. Never abbreviate, translate, reflow or paraphrase a literal, and copy it exactly when you answer.

Scope: an indented line qualifies the line above it.
Close: the last line is `. reply: none`, `. reply: by <UTC>` or `. reply: when <event>`.
Escape: a plain English line is always legal. Use one when the grammar cannot carry the meaning.
Header fields such as slug: and refs: stay as they are, above the facts.

Example:
! `work/foo` @ `1a2b3c4d` -> nix: next batch
= gate `unit` passes @ `orion` #told scout
- gate linux: not run
. reply: none
