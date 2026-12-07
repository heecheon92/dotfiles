# Brief for one slice

<!-- A builder starts with no memory of your conversation. Everything it needs is here or
in a file this names. Fill each part; delete these comments and any line that does not
apply to this project. -->

## Context (the same for every builder in this cut)

- **Project:** <two sentences: what the agent is, who uses it, in which languages>.
- **Where things are:** the cut plan at <path>; the decision records at <path>; the
  contract at <path>, revision <n>.
- **Read first:** <the project's own rules for contributors>.
- **Rules that matter here:** <e.g. synthetic data only, invented names; one way to do
  each thing; no unused code left behind; what may import what>.
- **You must not:** commit; call a real model; edit kept results; weaken a behaviour case;
  touch another codebase.
- **You are the only one editing this working tree.**
- **Where the plan and the code disagree, the code wins. Report the difference.**

## Target

Slice <ID> of cut <letter>: <its name>.

## Why

<!-- What a user or the owner experienced, with any real name or identifier replaced. One
short paragraph. -->

## What exists (read it first)

- <the code this builds on, by path and name>

## What must hold

<!-- Statements a test can show. Be exact about permission, identity and cost. State the
class of problem, not only the example. -->

- …
- <Where a lower setting or an existing path must be untouched: say so.>

## What you may decide

<!-- Leave the how to the builder unless the design is settled. Say what is open. -->

- …

## The contract

<!-- Only if another codebase will receive anything new. -->

Draft revision <n+1> of the contract with "Changes since revision <n>" at the top: what
changed, an example from the real entry point on synthetic data, whether a receiver built
for revision <n> still
accepts it, and what the receiver has to build. **Tell the lead as soon as it is written;**
the lead checks it and sends it.

## Proof

- Tests through <the real entry point> for: …
- <If the project keeps a domain-free core: the behaviour proven on its toy domain.>
- <If an existing path stays: its snapshot against <baseline>: 0 changed, 0 added, 0 removed.>
- The pinned model input changes only by <…>. Say exactly what differs.
- The full test suite once, at the end: only the known failures <names>.
- Diff check clean. Docs updated where they describe what changed: <which>.

## Report

- What you built, and each choice you made where the brief left it open.
- <Slice-specific items: e.g. each field with how it is classified and why.>
- What another codebase now receives.
- The snapshot and pinned-input results, where the slice has them.
- **Where the plan or a decision record and the code disagree.**
- **What you saw and did not fix.**
- The test output.
