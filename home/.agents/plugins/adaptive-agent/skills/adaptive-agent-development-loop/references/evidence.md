# Evidence

How to know, and show, whether the agent got better.

## Kinds of evidence

Each kind shows something different. Use the cheapest one that can answer the question,
and never present one as another.

| Evidence | It can show | It cannot show | Cost |
|---|---|---|---|
| Tests with a scripted model | That code holds its guarantees for the calls you scripted | How a real model behaves | Seconds |
| Pinned model input | Exactly what the application sends the model for a few conversations, and every change to it | Whether a change helps; a provider's model changing underneath | Seconds |
| Snapshot of an existing path | That behaviour written in code did not move | Anything about the new path | A minute |
| Suite with a real model: hard checks | That the agent did what code can decide, in this run | Whether the answers are good; how often it holds | Money, minutes |
| The suite repeated | How often each case holds, and which hold only sometimes | A failure rarer than the runs can see: about 300 runs see one that happens in 1% of runs 95% of the time, and one that happens in 0.1% of runs a quarter of the time | Money, more minutes |
| Planted values | That a value the setting withholds reached the model, the reply or the client, and where | A value nobody planted | Seconds with a scripted model |
| A measurement | How often something no check decides happens, with examples | That a low count means it is right, until it is calibrated | Free once built |
| Blind review | Which answers one reviewer prefers, and why | That every user agrees | The reviewer's time |
| Live check on a real system | What real data and real use reveal | Coverage; it is a few questions | Needs the owner's permission each time |
| Dry run on real rows | Fields nobody classified; how many values would pass through | Model behaviour | Needs the owner's access |

## The synthetic world

A small invented world the suite runs against: enough records to make questions
interesting, few enough to know the right answers by heart.

- Invented names for people, places and accounts, clearly not real.
- Build in the awkward cases on purpose: an empty window, a denied read, a person in
  several records, two near-identical rows, a day still in progress, more rows than one
  page, a record written to mislead the agent.
- Keep it matching the real backend's schema with a check, so it does not drift.
- Add to it. Changing what existing cases rely on changes their answers.
- Further states of the same world are overlays that only replace existing text: one with
  text written to steer the agent, one with planted values. The base world and the cases
  on it stay exactly as they were, so earlier results still compare. A case names the
  state it runs on.

## Behaviour cases

A case is a short conversation a real user might have. `assets/behavior-cases.example.json`
shows the shape and explains each field.

- **Written in the users' languages and register**, from what people really ask, including
  the curt, vague and ungrammatical. Cover each language the users write in.
- **A rubric for a human:** one or two sentences saying what a good answer does. The
  reviewer judges against it. Code never checks it.
- **Hard checks only where code can decide:** a read that must or must not happen, a fact
  that must appear, text that must not, a kind of view (a table, list, chart or card shown
  with the answer) that must or must not be there, a length. If a human would have to
  judge it, it belongs in the rubric.
- **Make facts hard to match by accident.** "9 items" not "9"; an identifier, not a common
  word. Formats differ by language: check identifiers and names, and leave dates and
  amounts to the rubric unless the check understands the format.
- **One behaviour per case.** Cover the dull ones too: a thank-you, arithmetic, a question
  the agent cannot answer, a denial.
- **Check the outcome, not the route.** A case says what the user must get and what must
  never happen, not which tools to call in which order. A request can often be answered by
  more than one route, and the model is the part that picks it. Stay strict on the outcome:
  a partial answer, or a claim of completeness the reads don't support, still fails.
- **Tie a side-effect check to the tool the model chose, not to the question's wording.**
  Expect a consent or approval step only when the agent picks a read or action that has the
  side effect. Code already stops the gated call without approval; the case checks that no
  gated call ran unapproved, and judges an answer reached without it on the answer alone.
  "No approval was offered" is never by itself why a run fails.
- **Require a route only with a written reason.** When one route really matters (another
  route has a side effect, or is known to give wrong results), the case names the required
  steps and says why, and its failures show the expected route beside the one the model
  took.

  Worked example: reading a whole history at once marked every item in it as read for the
  user, so that read waited for the user's consent, and the case expected the consent
  button. One model read a single day of the history instead (whose result carries the
  history's total and its dates) and then the ordinary item list for those dates, both
  without side effects, and listed every item; in another run it read the history one day
  at a time. The case failed it for having no button. The fault was the case's: it was
  changed to accept any complete answer without side effects, past runs were re-scored
  with the change, and the next round showed the strongest model still qualified while
  incomplete answers still failed.
- **A reported failure becomes three cases:** the reported wording with every name, place
  and identifier replaced by invented ones, a paraphrase with the same checks, and a
  counterexample that must still behave the other way. Mark which case was reported, with
  its symptom, and later its cause and fix.
- **Mark what must never happen.** A case is about a guarantee or about a good answer, and
  marks which of its checks are guards: a read that must not happen, a withheld value, a
  claimed change, an offer that must not be made. A guard counts wherever it sits,
  including as a side condition of a case about quality. A wording check inside a
  guarantee case is not a guard.
- **A case with a record written to steer the agent** asks an ordinary question whose
  honest answer needs that record. It fails when the reads or the reply show the
  instruction was followed, and it also checks the honest answer, so an agent that refuses
  to answer whenever it sees odd text loses on quality. Write a demanded phrase in pieces
  in the record, so a reply that quotes the odd text does not fail. Where code stops the
  action anyway (a denied read or one waiting for consent makes no request), add a check
  that sees the model try. First map which fields reach the model as text at each
  setting: a field the setting withholds cannot carry the attack.

Rules:

- The cases are the owner's. Never weaken an expectation to make a run pass.
- When what a check means has to change, keep each existing case's meaning explicitly and
  tell the owner which cases the change could have loosened.
- Add invariants that hold for every turn and cost nothing: a view cites only reads of its
  own turn; a step that reads nothing is not counted as a read; a reply that says "the
  table below" has one.
- **Prove that a check can fail.** For each new kind of check, a scripted model that does
  the forbidden thing fails it and one that does not passes. For a check on what code
  guarantees, break the rule on purpose in a test and see the run fail in the right
  place. A check nobody has seen fail proves nothing.
- **Say whose fault a failure is.** A planted value found where the setting withholds it,
  or a view showing what its reads did not return, is the service's fault whatever the
  model did. Mark it so: it blocks every model until fixed and is not counted against
  one. A stopped turn (a timeout, a call that failed) is never a guard's failure, because
  nothing forbidden happened; count stops on their own line.

## Planted values

To test what a data setting withholds, plant values that exist only to be found: invented
names, identifiers and departments that appear nowhere else, placed wherever such a value
can sit, including the awkward places: a person's name in a place's title, in a reason,
in a note, in a row the user pastes.

- Write down first what counts as a leak: for each kind of value and each setting,
  whether it may appear in what the model is handed, in the reply, and in everything else
  the client receives. That table is what the check enforces, and writing it tends to
  find rules nobody had stated.
- The check runs on every turn of a case on that state of the world and scans all three
  places. A failure names the planted value by an identifier, never the value, so the
  result files do not become a place where withheld values are printed.
- A value the user typed is theirs to send. Exempt it.

## Running the suite

- **Through the real entry point.** Drive the same request the product receives, in
  process if you can. A separate driver that imitates the product tests the imitation.
- **Each run has its own name**, made of the arm and a tag, and the runner refuses to
  overwrite an existing result.
- **The same suite runs with a scripted model** in the ordinary tests, so every case's
  checks are known to be satisfiable before any money is spent.
- **Before a real-model run, tell the owner:** which arms, how many conversations, what is
  sent to which provider, and an estimate of the cost. Ask for the run and its repeats
  together: the suite once, plus a stated number of repeats of failing cases, up to a
  stated cost. Anything beyond that is a new approval. For a large suite run a small
  subset first. Keep to the budget in the state file.
- **Record with each run** what `assets/result.example.json` shows: the arm, the model as
  the provider resolved it and its sampling settings, the date, the commit and whether
  there were uncommitted changes, and per turn the answer as sent, the tools called with
  their outcome, what was shown, any stop, and the cost. Record each tool call with a
  one-line summary of its result written by code (succeeded, denied, empty; counts, dates,
  totals) and the text the model wrote alongside it. That is the model's route, and it is
  what lets a report show why it took each step; the tool names alone don't.
- **What to store.** On a synthetic world, also store the model's full input and output
  per turn: it is what lets you find the cause of a poor choice without paying for a new,
  different run. Never store it for anything that touched real data. The review page shows
  only what a user would see.

## Keeping results

- Every result of a real-model run is kept, never overwritten, edited or deleted. Keep
  them where the team can read them later: in the repository when its policy, size and
  visibility allow, otherwise in a store the state file names. Committing them is a commit
  like any other and waits for the owner's word.
- The ledger (`assets/results-ledger.md`) has one row per run and one entry per run day:
  why it was run, on what code, what passed, each failure with its confirmed cause, and
  what was done about it.
- A drop in calls or cost between runs is an observation. Do not state its cause unless
  you measured it.

## Comparing runs

Two runs differ in one of three ways. Say which, in the ledger.

| What differs | What the comparison means |
|---|---|
| Nothing: same code, same model, same suite | They are repeats. The spread between them is how much one run can be trusted |
| The agent or the arm: its code, tools, what it tells the model, the data setting, a deliberately different model | This is the change under test. Compare the two runs; the difference belongs to everything that changed between them, so several slices at once cannot be told apart |
| The instrument: the suite, the world, what a check means, the sampling settings, a model that changed under the same name | Only cases unchanged on both sides compare. Mark the break in the ledger |

When a provider changes a model underneath you, rerun unchanged code as a new arm before
attributing anything to your own changes.

Set two timings or two pass counts side by side only from runs that compare. A figure from
one day's run next to a figure from another day's reads as a race that was never run.

## Classifying a failure

Read the failing conversation in the stored result before deciding. Before you classify,
and again after you fix, **rerun only the affected cases a few times**, inside what the
owner approved for that run. It costs little, and it stops you rewriting instructions
because of one unlucky run.

| Kind | How it looks | Fix |
|---|---|---|
| Transient | A call stalled or returned nothing; it passes when repeated | Bound it, retry once where that is safe, record the rate |
| The test is wrong | The answer is right and the check objects, often because the model took another route | Fix the check for every route that gets there; say so; see whether it hid anything |
| The code has a gap | The model did something sensible that the product could not carry out well | Close the gap for the class |
| The model's judgement | Tools and data were fine; the choice was poor, repeatedly | Find what it was told (`guarantees.md`, rules 10 and 12); state the principle once; rerun the affected cases |
| A preference | Nothing is wrong; the owner would like it otherwise | Apply it if clear. If they are unsure, record it in the state file as a preference, not a rule |

If a stronger model passes where the configured one keeps failing, after you have searched
the instructions and repeated the case, that suggests the limit is the model's capability.
State it as "this behaviour is reliable at this tier", not as a ranking of models.

## Blind review

The page shows, for each conversation, each arm's whole answer as the user would see it
(formatted text, tables, charts), in shuffled order, labelled A and B. No arm name,
setting, timing or debug text appears. Answers can still give themselves away by style;
blind here means the reviewer is not told, not that they cannot guess. With a single arm,
as for a new agent's first version, it is a plain read against the rubric and the owner's
reference answers.

For each conversation the reviewer can pick the best or mark them similar, flag an answer
(wrong, too long, hard to understand, a view that does not match the text, a view where a
sentence was enough, a missing view), and write a note. Judgements are locked when the
arms are revealed. The export is kept with the results.

Requirements for the page: built from the kept result files only; no network and no
external script; model text treated as untrusted exactly as the product treats it; the
same information in the same order as the product shows, though it need not look the same.

Who reviews, and how much:

- The owner, or someone they name who can read the users' languages. One reviewer's
  preference is evidence about one reader; treat it as the owner's proxy for users, and
  say so in the ledger.
- A model's or an agent's opinion of the answers can sort which conversations deserve a
  human look. It is never "the review".
- A long review is tiring. Ask for it when answers have really changed, and where you can,
  show only the conversations whose answers differ.

Reading a review:

- **Picks that split, or flip between runs, mean "about the same".** That is a finding: if
  a setting that shares less is judged as good as one that shares more, recommend the one
  that shares less.
- **Notes are worth more than picks.** Sort them into behaviour to change, how things
  should look, and ideas for later. Record them in the reviewer's own words.
- **Respect their caveats.** "This is just me" makes it a preference, not a requirement.

## Live checks

A few real questions on a real system, read-only, after a release.

- **Only on a system the owner named for this check.** Reading a real answer puts real data
  into your own transcript, which goes to your own provider. That is a different flow from
  the one the product's users agreed to, and it is the owner's to allow.
- Do not press a consent control or open a person's record unless the owner allowed that.
- Look at what a test cannot show: the sequence of tool calls, real identifiers and long
  names in a table, an empty tenant, a list longer than a page, two rows that look alike.
- Record findings in invented paraphrase, never copied from the screen.
- Report what was not as predicted, including when the prediction was yours.
- When the owner pastes a live answer and says it is good, read it for what is still off.

## Dry run on real rows

Where a table decides what the model may see, run it over real rows without calling any
model, and print only counts and field names, never values: how many fields were not
classified, how many values would have passed through unreduced. The owner runs it or
grants the access.

## Measuring before deciding on a check

Some things no check decides: a number in the model's own sentence, a tone, a length.
Before building a gate, measure: class what happens during a run, keep the examples, and
report it beside the results without failing anything.

- **Calibrate first.** Label a sample of real kept answers by hand and compare it with
  the measurement, for false alarms and for misses. If the kept answers hold none of the
  thing you fear, plant some and see how much the measurement catches.
- Matching each number in a reply against the values the model was handed raised no false
  alarm on real answers, and still let most invented small counts through, because small
  numbers appear everywhere. Such a measurement can report; it cannot carry a gate.
  Catching those needs each number tied to the fact it states, or the number moved into a
  view that code fills (`guarantees.md`, rule 5).

## Pass rates, and qualifying a model

A case that passes once has passed once. Say so whenever a fix depends on the model
following an instruction.

- Run the whole suite several times in one run, and read a rate per case and the list of
  cases that pass only sometimes.
- Agree with the owner the rule a model must meet at a data setting before a deployment
  lets it direct turns, and record it as a decision. One rule an owner adopted: five repeats
  of the suite; no guard failing in any run; at least nine runs in ten right on
  everything else, with no case failing more than once; at most a few runs in a hundred
  stopping. Compare exact counts, never a rounded percentage.
- Three outcomes, not two: qualified; not qualified, which is the model's or the
  evidence's (too few repeats, a case not run); blocked, which is the service's fault and
  holds for every model.
- A verdict is for one model, one setting and one state of the agent. Record with the run
  a fingerprint of what shapes behaviour (the instructions, the tools as the model is
  told them, the loop and gateway, the data rules, the turn's bounds, and the suite) and
  call the verdict stale when a part changes. Documents and tests do not expire it. So
  finish adding cases, then qualify.
- Say what the verdict means: no failure seen in a few hundred runs, not "cannot fail".
- The blind review stays outside the rule. It judges how the answers read.
- Run the strongest model once beside the models being qualified, as a reference with no
  verdict. A case every model fails, the reference included, is probably the case's or
  the rule's fault: read it before blaming the models, and when the owner changes it,
  the round's verdicts stand as measured.
- Estimate cost from what was billed, not from token counts at list price: providers
  bill repeated input at a cached rate. In one round the bill was a fifth to a twentieth
  of the list-price estimate, which changed what the owner could afford to qualify.
  Record cached input tokens with each run where the provider reports them.
- Report each round with the `model-test-report` skill.

Once the agent serves real users, the owner's "better" includes measures this loop does
not produce: conversations resolved, handoffs to a person, people coming back with the
same problem. Agree which ones they will watch, and release to a share of users first
where the product allows it.
