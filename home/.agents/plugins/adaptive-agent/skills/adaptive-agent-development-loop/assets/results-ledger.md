# Behaviour results

<!-- The one place that says what every kept run showed. Result files hold the detail; this
says what they mean. Add to it; never rewrite an old entry except to correct an error, and
say when you did. Nothing real goes in it: questions and findings are written with
invented names. -->

## What is compared

- **Suite:** <N> conversations, <M> turns, at <path>. Changes to the suite are listed under
  the run that first used them.
- **Runs** are named `<arm>.<tag>`, where the arm is a model with its settings, for
  example `model-x.reads-labels.r3`. A rerun gets a new tag.
- **Hard checks** cover only what code can decide. How the answers read is the review's
  job, and the reviewer is one reader standing in for the users.

## Results

| Run | Model as resolved | Settings | Date (UTC) | Commit | Hard checks | Model calls | Tokens in / out | Seconds | Cost | Picked best |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | | <sha>, "(dirty)" if uncommitted changes | passed/run | median per turn | median per turn | median per turn | per run | picks/judged, "–" if not reviewed |

## Runs

<!-- One entry per run day, newest first. -->

### YYYY-MM-DD · `<runs>` · <why, in a few words>

- **Why.** <What changed since the last run that this one is meant to show.>
- **Served by** <provider or local server>. **Code:** commit <sha>. **Suite:** <N>
  conversations, <repeats> repeat(s); <what is new>.
- **Against earlier runs this is:** a repeat / a change to the agent (<what changed, all of
  it>) / a change of instrument (<suite, world, check meaning, model version, sampling>;
  only cases unchanged on both sides compare).
- **Findings.** <Pass counts; stops; refused or failed tool calls; cost against budget.>
- **Failures**, each read in the stored result, and repeated <n> times:
  - `<case id>` ("<the question, with invented names>"): <what happened>. <Kind: transient /
    test wrong / code gap / model's judgement / preference>. <Confirmed cause, with where.>
    <What was done, or "open".>
- **What this cannot show.** <One sample; one model; a synthetic world; …>

## Reviews

<!-- One entry per blind-review export, kept beside the results. -->

### YYYY-MM-DD · <runs compared> · reviewed by <who> · <export path>

- **Judged before the reveal:** <n> conversations. **Picks:** <run>: <n>; <run>: <n>;
  similar: <n>.
- **Reading:** <what the picks mean; say when they split or flip between runs.>
- **Notes, in the reviewer's words, sorted:**
  - *Behaviour to change:* …
  - *How it should look:* …
  - *For later:* …
- **Done about it:** <slices, records, gaps, preferences noted>.
