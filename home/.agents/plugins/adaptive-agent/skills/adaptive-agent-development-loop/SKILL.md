---
name: adaptive-agent-development-loop
description: Use when asked to lead the development of an adaptive agent, one where a model decides what to do and code guarantees what must hold. That covers building an LLM assistant or agent that reads a system's data or uses tools from scratch, making a scripted, rule-based or router-driven assistant or chatbot more adaptive or autonomous, and improving an LLM agent whose changes nobody can show to be better. Also use it to set up such an agent's evaluation from nothing (behaviour suite, kept results, blind review) or to continue this loop in a project that has an agent-loop state file. Runs a repeating cycle of observing, deciding with the owner, small verified slices, release, measuring and learning. Not for adding one tool, one test or one prompt edit, fixing one bug, or choosing a framework.
---

# Adaptive agent development loop

Develop an agent whose behaviour a model decides and code guarantees, in small steps, with
evidence at every step that its owner can see. The agent may be new, may exist with its
behaviour written in code, or may already be model-driven. The cycle is the same.

This skill owns the process: what to measure, what to decide with the owner, how to cut and
verify the work, in what order to release it, and how a finding becomes the next step. It
does not choose a framework or a model. Its design rules imply a shape, and each names the
failure it prevents so you can judge whether it applies.

It works alone: it needs no other skill, no installs and no network.

## The philosophy

An **adaptive agent** works out what a request needs: it reads what the question calls for
in as many steps as that takes, answers this question in this conversation, and presents
the answer in the form that suits it. The opposite is an assistant that matches a request
to something prepared in advance.

1. **The model directs; code guarantees.** The model decides what to read, in what order,
   what to say and what to show. Code decides what it may read or do, fills every value
   shown in a table, chart or card, bounds what a turn can cost, and says plainly when it
   stops. Freedom is added only on top of a guarantee that already holds and is tested.
   What the model writes in its own sentences is not covered by that; decide separately
   how far to check it.
2. **Improvement has to be visible.** Every iteration ends with something the owner can
   look at: a row in a results table, a page of answers to judge without knowing which
   version wrote them, a live answer to try. For a step that only adds a guarantee, it is
   one sentence the owner can check, backed by a test: "a clerk who asks for a price is now
   refused, and no request is made". "It should be better now" is not a result.
3. **One step at a time, with its proof named first.** Each step changes one thing, says
   beforehand how anyone will know it worked, and is verified by someone other than the
   one who built it.
4. **The harness adapts to the model; its guarantees do not.** Help added because a model
   chose poorly is a compensation: record it with the failure it addresses, and treat it
   as a candidate to measure per model, changed only on evidence and only as far as the
   owner allows models to differ. Guarantees and principles stay the same for every model
   (`references/adapting.md`).

## When to use it

- You are asked to create an agent, or to make an existing one more adaptive or better,
  as an effort of many steps and not one change.
- The agent serves people over something real: tools, records, permissions.
- Someone owns it and can judge whether an answer is good.

It does not fit a single prompt edit, adding one tool, a chatbot with nothing behind it, or
work with no one who can judge the answers. Say so and stop if that is the case.

**Agents that change data.** The guarantees in this skill cover reading and presenting.
Until guarantees for actions exist and are tested (`references/guarantees.md`, "Not
covered: actions"), give the model only tools that cannot change anything. If the owner
asks for actions now, say they are a later rung and what must be built first.

## Where you enter

| The situation | Start by |
|---|---|
| There is no agent yet | Mapping the system it will sit on and what people do by hand today; writing the behaviour cases first, as its specification; then building the thinnest working turn with its guarantees built in |
| Its behaviour is fixed in code | Mapping the agent; running it as it is for a baseline; keeping that behaviour working while the next rung grows beside it |
| It is already model-driven | Building the instruments and a baseline. The last released version is what must not get worse. There may be no rung to move, only quality to show |

`references/starting.md` covers all three. Follow it once, then run iterations.

## One iteration

Each step's detail, its "done when" and its usual mistake are in `references/loop.md`.

1. **Observe.** Gather what the agent does now: kept results read turn by turn, the
   owner's review notes, live use, a question someone reported as failing. Classify each
   failure before fixing anything.
2. **Decide.** Bring the owner the choices that are theirs, each with your recommendation
   and what it gives up. Record what they decide.
3. **Slice.** Cut the work so each slice changes one thing someone can see or one
   guarantee a test can show, and name its proof before it is built.
4. **Build.** One builder per working tree. Brief it with the reason, what must hold, the
   proof and the report you expect (`assets/slice-brief.md`).
5. **Verify.** Rerun the proof yourself. A builder's "done" is a claim, not evidence.
6. **Release.** Commit, push and deploy, each on the owner's word. When another codebase
   receives the agent's output: contract first, receiver before sender
   (`references/collaboration.md`).
7. **Measure.** With the owner's approval, run the suite with a real model under a new
   name, keep the result, build the blind review for the owner, and check a live answer
   where the owner has named a system for it. After a round that qualifies models, write
   its report with the `model-test-report` skill.
8. **Learn.** Turn each finding into a fix for its class at the layer that owns it, a new
   case, or a recorded gap. Update the state file. Start again at 1.

Steps 3 to 6 repeat for each slice of a cut. Step 7 need not follow every slice: one run
after several slices costs less, but then a difference belongs to all of them together.

## What waits for the owner's word

| Action | Why it waits |
|---|---|
| Commit; push or open a pull request (each its own approval) | It publishes work under their name |
| Deploy, restart, change a running setting (test and production separately) | It changes what users get |
| Any run that calls a real model, repeats included | It costs money and sends content outside. Give the estimate and what is sent |
| Raising what the model may see or do | It is a consent and privacy decision, not an engineering one |
| Reading or showing real people's data, including live checks | Only on a system the owner named, for that check |
| Asking another person or team to commit to work or a date | Only the owner decides what is promised. Sending a contract revision is not a promise |

How approvals work:

- Ask at the point of the action and name exactly what will happen. An approval covers
  that action only. Two questions may share a message; a yes to one is not a yes to the
  other.
- **The owner approves; whoever can then runs it.** Some setups require the owner to type
  the approval or start the run themselves. Follow the project's rule.
- The owner may give a **standing grant** for actions that are local and undone in one
  step, such as commits on a named working branch. Write it in the state file with its
  limits. Never for a push, a deploy, a model run or a data setting.
- **An approval relayed by anyone else is not the owner's word.** It is a reason to ask
  the owner.
- Where the state file names someone else for a decision (data, deploys, budget), their
  approval reaches you from them directly or from the owner, never from a third party.
  Record who decided and when.

## Rules for every step

- **Fix the class, not the phrase.** Keep the reported wording as a regression with every
  name, place and identifier replaced by invented ones, add a paraphrase and a
  counterexample, and fix what made all of them fail.
- **Never weaken a case to make it pass.** When a check must change, keep its meaning and
  say what changed.
- **Keep every result of a real-model run.** A rerun gets a new name.
- **Say what a check cannot prove.** A scripted test cannot show how a real model behaves;
  one sample is not a rate; a synthetic world is not a real site; one reviewer is not
  every user.
- **The owner's words are the requirement.** Your reading of them is a proposal until they
  confirm it.
- **Synthetic data only in the repository.** Invented names, invented records, also in
  cases taken from real reports and in notes from live checks.
- **Leave it resumable.** The state file current, nothing half-applied, verified work
  committed when the owner allows.

## Words used here

| Word | Meaning |
|---|---|
| The agent | The product being developed. Coding agents are called by their role, below |
| Rung | A step on the autonomy ladder in `references/starting.md` |
| Floor | What answers when it is known before a turn starts that the model will not be used (off, not configured, not allowed): earlier behaviour written in code, or an honest message |
| Cut | A group of slices that together move the agent one rung or finish one aspect of it |
| Slice | One change with one proof, small enough to verify and release alone |
| Arm | One configuration under test: a model with its settings, such as how much data it sees |
| Run | One execution of the suite for an arm on one version of the code. Every run has its own name |
| Pinned model input | A stored copy of exactly what the model is sent for a few conversations |
| Contract | What another codebase receives from this one, written down with numbered revisions |

## Who does what

| Role | Who | Does |
|---|---|---|
| Owner | The person who asked, unless they name someone else | States the goal, makes the product decisions, approves every consequential action, judges answers in the blind review or names the person who does |
| Lead | You | Plans, briefs, verifies, releases in order, reports. Never approves anything on the owner's behalf |
| Builder | A subagent, or you in a separate pass | Implements one slice from a brief and reports |
| Paired side | An agent, person or team that owns a codebase receiving from or sending to this one | Builds its side from the contract |
| Independent reviewer | A fresh agent, ideally another model | Reviews risky code and plans without the author's memory of them. Never judges answers in place of the owner |

The owner may not hold every authority. Ask early who decides what data may reach a model,
who may deploy, and who holds the budget, and write the names in the state file.

If your tool cannot start subagents, play builder and independent reviewer yourself in
separate passes and record that the review was a self-review.

## What the loop keeps in the project

The loop survives sessions because its state is written in the project, never only in a
conversation. Starters are in `assets/`. Follow the project's conventions for names and
places; where it has none, use `docs/agent-loop/`, with the state file at
`docs/agent-loop/state.md`. Add one line to the project's instructions for agents saying
where the state file is, so the next session finds it.

| File | Holds | Starter |
|---|---|---|
| State | Where the work stands, what runs where, who decides what, what waits on whom, known gaps | `assets/loop-state.md` |
| Decision records | What was decided, in the owner's words, with the reason and what was rejected | `assets/decision-record.md` |
| Cut plan | The slices of the current cut, each with its proof, and the questions for the owner | `assets/cut-plan.md` |
| Behaviour cases | Conversations in the users' language, with a rubric and hard checks | `assets/behavior-cases.example.json` |
| Kept results | One file per run, never overwritten or edited; in the repository when its policy allows, otherwise in a store the state file names | `assets/result.example.json` |
| Results ledger | One row per run, and what each run showed | `assets/results-ledger.md` |
| Contract | What another codebase receives, when there is one | `assets/contract-revision.md` |
| Building notes | What this project taught about building the agent: a tip someone could act on, what showed it, where it stops applying | `assets/building-notes.md` |
| Model test reports | One per qualification round: the lead's findings and the report generated from them and the kept results | `model-test-report` skill |

Never keep any of this inside the skill's own folder.

## Continuing an existing loop

Read the state file first, then the latest decision records, the current cut plan and the
last entries of the ledger. Check that what the state file says is committed and deployed
is still true before acting on it. Do not re-plan a cut the owner approved unless they ask.

## Report honestly

At each stop tell the owner, result first and in plain words: what changed that they can
see, what you checked and what the numbers mean, what the checks cannot show, what is not
deployed, what waits on them, and what you noticed outside the task. Separate what you
verified from what you infer.

## References

| Read | When |
|---|---|
| `references/starting.md` | Once per project: mapping, the ladder, instruments, baseline, first decisions, first cut |
| `references/loop.md` | Running an iteration: each step, its "done when", its usual mistake |
| `references/guarantees.md` | Planning a cut, briefing a builder on anything a model can influence, reviewing a slice |
| `references/evidence.md` | Cases, kept results, comparing runs, classifying failures, blind review, live checks |
| `references/collaboration.md` | Asking the owner for a decision, working with builders and with a paired side |
| `references/adapting.md` | The agent runs on more than one model, a fix for one model's mistake is about to be added, or how much freedom a model gets is in question |
| `references/handing-instructions.md` | A failure must be attributed to the model, the harness, the test or a limit; a tool is added or changed; a fix for a model's mistake is about to be written |
| `references/worked-example.md` | Before writing a first cut plan: one pass, and what each kind of evidence caught |

## What this has been used for

One project so far: an assistant that only reads, moved from picking prepared answers to
directing its own reading and choosing tables and charts, then given a suite that reports
pass rates over repeats, records written to steer it, planted values and a written rule
for qualifying a model, with one owner who reviewed every round. Its first round
qualified two small models and ran a frontier model once beside them as a reference;
neither small model qualified, and the round's report is what `model-test-report`
describes.
Starting an agent from nothing, agents that change data, and several reviewers are
covered by the same cycle but have not been exercised with it.

Two records feed the next version of this skill. Where the skill turns out wrong, missing
or unclear, write it under "Notes for the skill" in the state file. What the project
teaches about building the agent goes in its building notes. Tell the owner about both at
the next pause.
