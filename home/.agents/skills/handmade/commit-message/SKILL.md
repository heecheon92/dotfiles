---
name: commit-message
description: "Use when writing or reviewing a git commit message. Makes the message a usable record of what changed and why, for someone reading the history later. Covers content only: the repository's convention or commit skill still decides format, staging, and whether to commit."
---

# Commit message

Write for a reader who has only `git log`: a maintainer tracing a bug, or
someone compiling what was done this quarter. They cannot see this session,
the chat, or the ticket. The diff shows what the code is now; the message
carries what the diff cannot show.

This skill does not authorize a commit, choose what to stage, or replace the
repository's format. Where the repository has a convention, template, or
commit skill, that decides language, prefixes, and length.

## Before writing

1. Read the staged diff (`git diff --staged`), not your memory of the session.
2. Read the convention in use: `git log --no-merges -15 --format=%s`, any
   commit template, and the contribution or agent docs.
3. If the diff holds unrelated changes, say so and propose a split. One commit
   solves one problem.

## Subject

- Say what now behaves differently: name the thing and the effect. It should
  complete "this commit makes the project ___".
- It must make sense alone in a one-line log. "Fix bug", "Update", "수정",
  and "Phase 1" tell the reader nothing.
- With no repository convention: imperative mood, no trailing period, about
  50 characters and never past 72, prefixed with the area or type the recent
  history uses.

## Body

Leave it out when the subject says everything (a typo, a rename, formatting).
Otherwise record whichever of these apply, most important first:

- **Problem.** What was wrong or missing before, as a user or caller saw it.
- **Why this way.** The reason for the approach, and any alternative that was
  rejected and why.
- **Numbers.** Before and after, with the unit and how it was measured;
  versions as `from → to`.
- **Decision.** What was decided, by whom, and when, if the source does not
  show it.
- **State.** For partial work, what works and what is still missing. For a
  revert, what it undoes and why. What was verified, and what is known to be
  untested.
- **Impact.** A breaking change, a migration step, or a setting someone must
  change.

Put the fact in the message itself; a link alone fails the reader who cannot
open it. Issue and ticket references also go in trailers, in the form the
repository uses.

## Only what is known

- State a reason, number, requester, or test result only when this session
  established it: the user said it, a command printed it, or a document you
  read states it. Never infer the reason from the diff.
- If the reason is unknown and the change does not explain itself, ask once
  when confirming the commit. Without an answer, leave it out and say that you
  did.
- Write "fixes" only for a fix that was verified. Otherwise say what was tried.
- Keep secrets, credentials, and personal data out of the message.

## Check

- Someone could write one accurate status-report line from the message alone.
- After committing, read `git log -1 --format=%B` and confirm no template
  comment lines or placeholders ended up in it.

## Example

Weak: `fix: login bug`

Better:

```text
fix: keep users signed in when two requests refresh the token

Two requests refreshing at the same moment each stored a token, and the
older one won, so the next request was rejected and the user was logged
out. Serialize the refresh per session. Retrying was rejected because a
retry can reuse a token the server already revoked.

Verified with 50 parallel requests locally; not yet run on staging.

Fixes #123
```
