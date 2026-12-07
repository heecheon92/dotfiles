# Starting in a project

Do these once, in order, before the first iteration. The point is to know what you have,
agree where it is going, and be able to show the difference later.

Three situations share these steps. Where they differ, the step says so:

- **New:** there is no agent yet.
- **Fixed:** an agent exists and its behaviour is written in code.
- **Model-driven:** an agent exists and a model already decides what it does.

## 1. Map what is there

Read the code and, where it is safe, run it. Do not rely on a README. Run against a sandbox
or stand-in; ask the owner before touching anything that holds real data or calls a real
model. Write the result
as the "As it is" section of the state file.

**Fixed or model-driven: map the agent.**

- **The entry point people really use.** Which request does a submitted question become,
  and which component answers it? If there are several paths, list each and when it is
  taken. Changes go to the path users are on, not to the one that is easiest to test.
- **What is fixed in code:** a router that picks one of N prepared capabilities, reply
  templates, keyword rules, fixed flows.
- **Where a model is called**, with what input, and what happens when the call fails.
- **How it is tested today.** Which tests would notice a behaviour change?

**New: map the system and the work.**

- **What people do by hand today** to get the answers the agent should give: which
  screens, which reports, whom they ask.
- **What they actually ask**, in their words. Support logs, chat history and the owner's
  memory are sources; reading real logs is the owner's to open, and nothing real is copied
  into the repository.

**All three: map what the agent can reach.**

- **What it can read and do.** Every tool or backend call, what it returns, and whether it
  can change anything.
- **Who the user is and how that is known:** a signed-in session, an account, a guest who
  gives a reference number. Code establishes identity, never the model.
- **Who authorises what.** Where a user's permission is checked, where a request is bound
  to that user's own scope (their tenant, site, account, orders), and where the user's
  consent is asked. Note every place a model's interpretation could reach data without
  passing those checks.
- **What it remembers.** Where conversation state lives and what a restart loses.

Report problems you find on the way, with evidence. Do not fix them yet.

## 2. Hear the goal in the owner's words

Ask what they want the agent to do, and what must not get worse. Keep their sentences.
Then restate the goal as behaviour someone could observe:

> "Help people like a good agent would" becomes: it answers every part of a message in
> one reply; it reads what the question needs, in as many steps as it takes; it shows a
> table when rows matter and a sentence when one number was asked; it says what it could
> not check and what the person can do next.

Have them confirm or correct the restatement.

Ask also:

- **Who are the users, and in which languages do they write?** The owner, or someone they
  name, must be able to read every language the cases are written in.
- **What does "better" mean to them once it is live?** For an agent that serves the public
  it may be resolved conversations or handoffs to a person. This loop's evidence stops at
  review and live checks; agree which live measures they will watch.
- **Will this kind of agent be built elsewhere?** If so, the part that is not about this
  domain is worth keeping separate (`guarantees.md`, "Optional").

## 3. Place it on the ladder

The ladder names where the agent is and what the next step is. It is this skill's framing.

| Rung | Who decides what | Code must already guarantee |
|---|---|---|
| 0. Scripted | Code matches the request and writes the reply | Nothing new |
| 1. Routed | A model picks one prepared capability; code does the rest | The pick is validated; a wrong pick cannot reach data the user may not see |
| 2. Directed reading | The model decides what to read, over several steps, and writes the reply | Every read passes one gateway; the model is offered only tools that change nothing; what tools return is treated as data; the turn is bounded; stops are honest |
| 3. Composed answers | The model also chooses what to show and in which form | Every row and number shown in a table, chart or card is filled by code from that turn's reads |
| 4. Proposed actions | The model proposes a change; a person confirms each one; code carries it out | Proposals are exact and expire; confirmation arrives by a channel the model cannot write; every action is logged and can be undone or is small |
| 5. Delegated actions | The model acts inside a delegation its user gave | The delegation is narrow, revocable and audited |

Agree with the owner where the agent is and which rung is next.

- **Move one rung at a time.** Each rung's guarantee is built and tested before the rung
  is switched on.
- **A new agent may start at rung 2.** There is no need to build rungs 0 and 1 first. It
  does not start at rung 4.
- **When the owner asks for something several rungs up**, say which rung it is, what must
  be guaranteed first, and propose the nearest rung as the step now. Record their answer.
- **A model-driven agent** may already sit at rung 2 or 3 without the guarantees in the
  right-hand column. Then the first cut builds those, and no rung moves.

## 4. Build the instruments, then take a baseline

Without these you cannot show that anything improved. `evidence.md` describes each.

1. **A synthetic world:** a small invented tenant or account set with enough records to
   ask real questions.
2. **A behaviour suite:** twenty to thirty conversations in the users' own languages. Each
   has a rubric for a human and hard checks only where code can decide.
3. **Kept results and a ledger:** one result file per run, never overwritten, and one
   ledger row per run.
4. **A blind review:** a page that shows versions' answers to the same conversation side
   by side without saying which is which.

The baseline:

- **Fixed or model-driven:** run the agent as it is through the suite. If that calls a
  real model, it waits for the owner's approval like any run.
- **New:** there is no agent to run. The baseline is what a user gets today. For a handful
  of cases, have the owner say or write what a good answer would be; those become the
  reference the first version is judged against.

Where the next step can be tried cheaply, try it as a **pilot**: a throwaway driver that
answers the same suite the new way, outside the product, on the synthetic world only. Its
run is approved like any other. Put baseline and pilot in one blind review. The owner's
picks and notes are reactions to real answers, which makes them better requirements than
predictions. Write them down as numbered requirements. A pilot has none of the product's
guarantees, so its answers show what is possible, not what is safe. Delete it once the
real path exists.

## 5. Record the first decisions

Bring these to the owner as choices, in the form `collaboration.md` gives under "Asking
for a decision". Each goes in a decision record (`assets/decision-record.md`).

- **What the model may see.** Often a few data levels: nothing; the question only; records
  with people replaced by labels; records as the screens show them. Ask who has the
  authority to decide this. It may be a privacy or legal owner, not the product owner.
- **Who switches it on, and the default.** The least until someone with authority chooses.
- **What a turn may cost:** time, model calls, size. And a budget for evaluation runs.
- **What happens when it stops:** a plain reason, a next step, a person to hand over to
  where one exists. No silent switch to another path.
- **The floor:** what answers when the model is off or unavailable.
- **What happens to what is replaced:** retire the old way, or support both for a time.

## 6. Plan the first cut

Read `guarantees.md` before slicing, and `worked-example.md` for what a pass looks like.

**What is forced:** a guarantee is built and tested before the freedom it protects is
switched on. **What is not:** building every guarantee before anything visible. Prefer the
order that shows the owner something soonest without breaking the first rule.

| Entering as | A first cut that works |
|---|---|
| New | A thin working turn: one entry point, the gateway, two or three reads, bounds and honest stops, the suite running through it. Guarantees are built in from the first line |
| Fixed | The guarantees the next rung needs, proven without changing the product, then the new turn beside the old path behind a switch that is off |
| Model-driven | The instruments, plus whichever guarantees are missing, with the product's answers unchanged |

Later cuts usually widen what the agent can read, then what it may choose to show, then
qualify it: repeated runs for pass rates, a wider set of records written to mislead it
(the first such case is in the suite from the start, `guarantees.md` rule 4), and other
model tiers.

Write the cut as a plan (`assets/cut-plan.md`): the slices in order, each with what it
changes, where, its proof and its state; then the questions the owner must answer, each
with your recommendation. Have a fresh agent review the plan when the cut touches
permission, identity or money.

**Stop and wait for the owner to answer the plan's questions.** Then run the first
iteration with the smallest slice that proves something.
