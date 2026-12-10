# One iteration, step by step

Each step says what to do, when it is done, and the mistake that is easy to make.

## 1. Observe

Collect what the agent does now, from every source you have:

- the kept results of the last runs, read turn by turn, not only the pass counts;
- the last review: picks, flags and notes;
- live use: what the owner or a paired side saw on a real system;
- a question someone reports as failing.

For each failure, find the part that stopped and the confirmed reason, then classify it
(`evidence.md`, "Classifying a failure"). The kind decides the fix.

**Done when** each finding has a kind and a cause you confirmed in code, in what the model
was sent, or in a stored result.

**Easy mistake:** fixing from the summary line. A pass count does not tell you what to
do; the failing conversations, read in full, do.

## 2. Decide

Sort what you found into what is yours to decide and what is the owner's
(`collaboration.md` has the table). Bring theirs as small choices, in the form given under
"Asking for a decision". When they answer, write it where it will outlast the
conversation: a decision record for a product rule, the cut plan for an ordering, the
state file's known gaps for something deferred.

**Done when** nothing you are about to build rests on a product choice the owner has not
made.

**Easy mistake:** building around a plan you think is wrong. Say so first, once, with the
reason. Then follow their call.

## 3. Slice

Cut the work so that each slice:

- changes one thing someone can see, or one guarantee a test can show;
- names its proof before it is built: which tests, which snapshot, which case in the suite;
- can be verified, committed and released alone;
- says what it must leave unchanged.

Order slices so a guarantee comes before the freedom it protects, and so whatever receives
a new shape can ship before whatever sends it.

For a slice that only adds a guarantee, write the one sentence the owner will be able to
check when it is done.

**Done when** every slice in the cut plan has its proof filled in.

**Easy mistake:** sizing a slice by files. Size it by what can be proven. A slice that
"adds the tool, the view and the frontend" has three proofs and is three slices.

## 4. Build

Give each slice to one builder with a brief (`assets/slice-brief.md`) that carries
everything the builder cannot know: why the slice exists, what must hold, the proof, and
the report you want. A builder starts with no memory of your conversation.

- **One builder per working tree.** Two in one tree produce a tree neither of them tested.
  Separate working trees in parallel are fine if you integrate them and verify again.
- Tell the builder that where the plan and the code disagree, the code wins and the
  difference must be reported.
- Tell the builder what it must not do: commit, call a real model, edit kept results,
  weaken a case, touch another codebase.
- State the class of problem, not only the example. "Make this question work" gets a
  special case; "a chosen view must be able to draw rows from several pages of one list"
  gets a fix.

**Done when** the builder reports, or stops. If it stops without reporting, inspect the
working tree before anything else; it may have died in the middle of an edit.

**Easy mistake:** editing the same tree while the builder works. Use the time for the
owner's questions or the paired side.

## 5. Verify

Rerun the slice's proof yourself, from a clean state:

- the full test suite, comparing failures against the known ones by name;
- the snapshot of an existing path, when the slice could touch it;
- the pinned model input: read what changed in what the model is sent;
- a whitespace and conflict check on the diff;
- for a change someone will see, the surface itself.

Read the builder's "where the plan and the code differ" and "seen and not fixed" lists.
Decide each item: accept, fix now, record as a gap, or take to the owner.

**Done when** you have seen the proof pass in your own run, and every reported difference
has a decision.

**Easy mistake:** repeating the builder's numbers to the owner. Report only what you ran.

## 6. Release in order

When nothing else receives the agent's output, skip to the commit.

1. **Contract.** If another codebase receives anything new, the next revision of the
   contract is written (the builder may draft it; you check and send it) and goes to the
   paired side as soon as it exists, before the slice is finished (`collaboration.md`,
   "With a paired side").
2. **Receiver first.** If the receiver rejects shapes it does not know, it must accept the
   new one before the sender produces it. Get its confirmation by a test on its side.
   Where receivers cannot be redeployed (installed clients, third parties), make only
   changes an old receiver tolerates.
3. **Commit** on the owner's word: only the slice's files, with a message that says what
   changed and what was proven.
4. **Push** on the owner's word, as its own approval, then check that the remote has the
   commit.
5. **Deploy** on the owner's word, a test system and production as separate approvals:
   from committed code, never from a tree a builder is editing. Check health afterwards,
   confirm the settings you did not mean to change, keep the previous build for rollback
   and say where it is.

**Done when** the state file says truthfully what is committed and what runs where.

**Easy mistake:** deploying the sender because "it is only an optional field". A receiver
that validates strictly refuses the whole reply for one unknown key.

## 7. Measure

- **Ask the owner to approve a real-model run**, stating the arms, the number of
  conversations, what is sent where, and the estimated cost. Then it is run by whoever the
  project's rules say: you, or the owner in their own terminal.
- **Keep the result files** and add the run to the ledger: what was run, on which code,
  what passed, what failed and why, and how it compares with earlier runs
  (`evidence.md`, "Comparing runs").
- **Rerun the affected cases a few times** when a result will decide a fix, within the
  repeats and cost the owner approved with the run.
- **Build the blind review** from the kept results and give it to the owner, or to the
  person they named to judge answers.
- **Check live** only on a system the owner named for it (`evidence.md`, "Live checks").

**Done when** the run is in the ledger with its failures explained, and the owner has
what they need to judge.

**Easy mistake:** calling a fix proven because a scripted test passes. If the fix changes
what the model is told, only real runs show whether the model follows it, and one run
shows it once.

## 8. Learn

For each finding, apply the fix that belongs to its kind (`evidence.md`, "Classifying a
failure"). Something bigger than a fix goes to the state file's known gaps, or to the project's
roadmap if it has one, in the owner's words.

Then update the state file: what is done, what runs where, what waits on whom, what was
seen and not fixed. Add a line to its house rules for anything the owner corrected that
will apply again, and to its "Notes for the skill" for anything this skill got wrong or
did not cover.

When the finding would help on the next feature, or on another agent, add it to the
project's building notes (`assets/building-notes.md`): the tip as one sentence someone
could act on, what happened here that showed it, and where it stops applying. A tip with
nothing behind it in the project is an opinion; leave it out. The owner may be learning to
build agents from this project, and these notes are what they take to the next one.

**Done when** someone with no memory of this session could continue from the state file.

**Easy mistake:** treating a full pass as the end. A full pass means the checks have
nothing more to say. The review says how the answers read, and its notes are the next
iteration's input.

## Pausing

When the owner pauses or the session may end: stop builders and have them leave the tree
clean or their work saved as a patch; commit verified work if the owner allows; write the
state file; say exactly what is finished, what is half done and where it is saved.
