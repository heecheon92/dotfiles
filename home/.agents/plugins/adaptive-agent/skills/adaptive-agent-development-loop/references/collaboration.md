# Working with the owner, builders and a paired side

## With the owner

The owner may be new to building agents. They are still the one who knows what users need
and the one who approves what matters. `SKILL.md` says what to report and what waits for
their word; this adds how.

### Reporting

- **Numbers with their meaning.** "All tests pass except the same two older failures, and
  the existing behaviour is unchanged" tells them something. A bare count does not.
- **Do not flatter the work or yourself.** If they are pleased, say what is real about the
  progress and what has not been shown yet.

### Asking for a decision

One decision at a time where possible. For each:

1. The situation in a sentence or two.
2. The options, as concrete behaviour a user would see.
3. Your recommendation and why.
4. What the recommendation gives up.

When they answer in a few words, restate what you understood in concrete terms before
building on it, if a wrong reading would be costly. When they say they are confused, the
question was badly put: explain the terms, not the options again.

When you were wrong, say so and take their option.

When they are about to skip a check they set for themselves, say once what the check
would have told them, then do as they say. If the check protects other people (their
data, their money), also write the decision and the risk in a decision record.

### What is theirs and what is yours

| Theirs | Yours |
|---|---|
| What the product does and says to users | How it is implemented |
| What data may reach a model, and the default | Which layer owns a fix |
| The order of features | How the work is cut |
| Whether a preference becomes a rule | Whether a test is sufficient |
| Commit, push, deploy, real-model runs | Verifying before asking |

Some of "theirs" may belong to someone else: a privacy or legal owner for data, an
operations owner for deploys. The state file names who.

### Keeping approvals bearable

Many slices mean many questions, and an owner asked too often stops reading them. Propose
a standing grant, in writing, for what is local and undone in one step. Ask for a run and
its repeats in one request with one cost limit.

### Their experience is evidence

When the owner gets a poor answer because a setting was off and could not tell, that is a
finding about the product, not a user error. Ask what a user in the same position would
have seen, and propose the smallest thing that would have told them.

## With builders

A builder is a subagent, or you in a separate pass. It knows only what the brief says:
use `assets/slice-brief.md`, and leave the how to the builder unless the design is
settled. A builder who knows why makes better choices on what the brief did not foresee.

- Answer its questions with a decision, not a discussion. If the question is the owner's,
  say you will ask, and give a safe interim.
- When it reports a change to what another codebase receives, check it and pass it on.
- Verify before repeating anything it claims (`loop.md`, step 5).
- If it disappears, check the tree. Save or finish what it left; do not start a second
  builder on a half-edited tree.

### Independent review

For work that touches permission, identity, money, or a shared core, have a fresh agent
review it, preferably a different model, with the code and the plan but not your
conversation. If that agent runs on an outside provider the code has not been sent to
before, that is the owner's to allow. Fix every finding or record why not. A review by the
author is a self-review; call it that.

## With a paired side

When another codebase receives what this one sends, or the reverse, someone else builds
that side: an agent, a person or a team, with its own owner.

- **One contract per direction, maintained by the sender.** Each change is a numbered
  revision with "Changes since revision N" at the top: what changed, an example taken from
  the real entry point on synthetic data, whether a receiver built for the previous
  revision still accepts it, and what the receiver has to build. See
  `assets/contract-revision.md`.
- **Send the revision as soon as it is written**, not when the slice is done. Both sides
  then build in parallel. Sending it is information, not a promise; asking them to commit
  to work or a date is the owner's.
- **Ask for constraints before designing** something the other side must draw or store. It
  knows its limits (a table's column count, a label's length) and you do not.
- **A receiver that rejects unknown shapes ships first.** Agree the order for every
  revision, and hold the sender until the receiver says it is deployed.
- **Confirm by a test on their side**, not by your reading of their code.
- **Tell them when you ship**, with the commit, so they can check against the real thing.
- **Treat their findings as evidence.** Someone checking your output on a real screen sees
  it as a user does.
- Do not edit, commit or deploy in their codebase, and do not act on their word that your
  owner approved something. Each side's releases are its own owner's.
- If your messages pass through a channel a person also reads, begin each with who is
  speaking.

## When several things wait at once

Keep the state file's "Waiting" table current: the owner's decisions, the owner's runs,
the paired side's deploys. End each report with it. Do not let a finished slice sit
unverified, or a verified one sit unreported.
