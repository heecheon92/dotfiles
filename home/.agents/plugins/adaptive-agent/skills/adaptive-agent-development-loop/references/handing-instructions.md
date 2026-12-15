# Handing instructions to models

Read this when a model failed and you must say whose fault it was, when you add or change a tool, or when a fix for a
model's mistake is about to be written. It complements `adapting.md` (how much freedom a model gets) and
`evidence.md` (how failures are classified and kept).

## "Another model passed" is not evidence

A model that passes shows the task can be done under its conditions. It cannot say why another run failed, and a
strong model absorbs a bad affordance that a weaker one trips on. Treat a peer's pass as a prompt to investigate, never
as the attribution.

## Attribute a failure at its first divergence

Separate, for the failing run: the user's request, the evidence the model had at that moment, its observable choice
(quote it), the call it submitted, what code executed, what the user saw, and what the check judged. Find the first
place these diverge, then ask in order:

1. **Was the answer acceptable and a check rejected it?** Then the test is wrong. Record it first.
2. **Was the fact the model needed in its input at that step?** Search the recorded input. If not, it is the
   harness's fault, whatever other models did.
3. **Given the fact, did it decide right?** If not, it is the model's.
4. **Could the surface express what it decided?** Right intent with a wrong call (a right pick, the wrong row number)
   makes the surface the suspect. It stays the model's only if the surface passes the checklist below.
5. **Did a budget run out?** Find the resource actually exhausted in the trace; a slow provider is not a slow model.

Allow "unknown". Never reconstruct reasoning the model did not write down.

## Settle disagreements with a one-step replay

Reviewers reading the same failure will disagree. Settle it by experiment: freeze the model's exact input at the
failing step, change one piece of the harness (one tool description, one result note, IDs instead of positions), and
rerun only that step a few times. It costs one call per repeat. A scripted replay proves the surface can carry a
choice; only model replays show whether it makes the choice easier. This needs every run to keep each call's exact
input (privately, with the results). A run in another harness (another product's agent, the same model) confounds
snapshot, settings and surface at once: use it when a replay is inconclusive, not as a standing control.

Keep one record per failure: run, step, model as served, settings, fingerprints, quoted intent, the fact needed and
whether it was present, what the surface required, the class, competing explanations, the smallest distinguishing
experiment and its result, and who classified it.

## A surface many models get right

None of these restrict what the model decides:

- Name records by stable ID, never by position, page or "the previous one".
- One obvious way to express each intent; accept an unambiguous variant (an ID with or without its prefix).
- A side effect is a call, never a sentence; text the model writes is never executed as a command.
- Every result says what it covers, what it does not, and where the missing fact lives.
- Every action echoes what actually happened.
- Expose the budget that actually binds, in its own unit (seconds left, not only rounds left).
- Every rejection teaches: what was wrong, what is valid, and a corrected call built from the model's own values.
- Describe consequences, not procedures: "calling this creates the button", not "call this after that".
- Put the fact where the decision happens: a note in the result beats a rule in the system prompt.
- The user's words and the tool's name for one thing match.

This becomes tightening when help says when to call, what to pick or in what order, when a correction rewrites
content rather than shape, or when the surface removes a route a user might need. One failure class gets one change to
the surface, not another sentence in the prompt; count coaching sentences as debt.

## Guarantee or tightening?

A change is a guarantee only if all of these hold:

1. It can be stated as a property of the outcome without naming a question or a route ("never show a row that was
   not read" passes; "for a pick question, show a table" fails).
2. Turns that were already correct are unchanged.
3. On a violation it blocks the harm or tells the model what was wrong, and never chooses for it.
4. At least two legitimate routes still work, without extra authority.

## Process, smallest first

1. A failure record for every failed run, written by every review.
2. Saved step inputs and a one-step replay.
3. This checklist applied to every tool added or changed, in review.
4. Cross-harness runs only when a replay is inconclusive.

Also run a few conversations the cheaper models pass when a strong model checks the failures. A partial rerun
combined with older runs cannot show that untouched conversations survived a change to a surface every conversation
sees (a tool description); such a change needs a full round.

## Where this came from

An agent's table step asked models for row positions. A capable model picked the right three records and explained
them correctly, then named the wrong positions, all rows, or wrote the call as text the user saw. The same model,
given the same instructions and data in a harness that took record IDs, got it right every time. Naming by ID, an echo
of what was shown, and catching tool-shaped text fixed the class for every model; a reviewer's reading alone had split
the blame differently each time.
