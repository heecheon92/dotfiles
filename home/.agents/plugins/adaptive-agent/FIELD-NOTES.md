# Field notes

What using the skill on real projects taught, newest first. The skill is revised from
these notes, not from memory.

This file is for whoever maintains the plugin. It lives at the plugin root, outside the
skill folder, so a coding agent using the skill never reads or writes it. The agent keeps
its notes in the project's own state file, under "Notes for the skill"; copy the useful
ones here when a project reaches a pause.

**Nothing that identifies a project goes in this file:** no product, company, person,
customer or site names, and no figures that would. The repository is public.

## How to add an entry

```markdown
## YYYY-MM · <kind of agent, in a few words> · entered as new / fixed in code / model-driven

- **Used for:** <which rungs, how many rounds, who reviewed>.
- **Worked as written:** <what you would not change>.
- **Missing or wrong:** <what the skill did not say, or said wrongly, and what happened>.
- **Changed in the skill because of it:** <file and what, or "not yet">.
- **Still unproven:** <what this use did not exercise>.
```

Keep an entry to what would change the skill. A note that only agrees with it is one line.

## 2026-12 · the same read-only assistant: cases that pinned one route · fixed in code

- **Used for:** three models, five repeats, two data settings; one round after the change.
- **Worked as written:** "the test is wrong" as a failure kind; re-scoring kept results
  instead of paying for a rerun.
- **Missing or wrong:** the skill said what a case checks but not that it must not pin the
  route. A case expected a consent button because the question "needed" a gated read; a
  model answered completely by two other routes without side effects and failed. The
  consent check was tied to the question's wording instead of to the tool the model chose.
  Kept results also recorded only which tools were called, not what each returned, so a
  report could not show why the model took each step.
- **Changed in the skill because of it:** `references/evidence.md`: check the outcome, not
  the route; tie side-effect checks to the tool chosen; require a route only with a written
  reason; record a per-call result summary and the model's accompanying text; "the test is
  wrong" names the other-route cause.
- **Still unproven:** a required route has been built and tested only on a sample case.

## 2026-12 · the same read-only assistant: its first qualification round and report · model-driven

- **Used for:** two small models qualified at two data settings with five repeats each,
  a frontier model run once beside them as a reference, and a report of the round
  published for the owner and the people choosing a model. One owner; builders on a
  second model.
- **Worked as written:** the rule with its three outcomes; guards apart from quality;
  the fingerprint, which marked the verdicts stale when one case later changed.
- **Missing or wrong:**
  - nothing said how to report a round. The owner found the report built for it "clean,
    easy to understand" and asked for it in the plugin;
  - cost was estimated at list price. The bills were a fifth to a twentieth of the
    estimates, because repeated input is billed at a cached rate; an estimate five times
    too high had nearly ruled out qualifying the reference model;
  - every model failed one case, the reference included; the rule measured the wrong
    thing, and the owner changed it after the round. Nothing said to read such a case
    before the models;
  - the first draft of the report was written for the lead: tool names, case ids and
    product rules left unexplained. The owner asked for wording for someone who knows the
    product, not the agent.
- **Changed in the skill because of it:** a second skill, `model-test-report`, with the
  format, examples and a page renderer; `evidence.md`: the reference model, a case every
  model fails, billed cost; `SKILL.md` step 7 and the files the loop keeps.
- **Still unproven:** a model that qualifies; a locally served model under the rule; a
  report read by someone other than the owner.

## 2026-12 · the same read-only assistant: a qualification cut and a first offered action · model-driven

- **Used for:** one cut of six slices that adds no feature (pass rates from repeats,
  records written to steer the agent, planted values, a measurement of numbers in the
  model's sentences, a rule for qualifying a model); before it, a control the model can
  offer that starts an existing guided flow; and an illustrated explainer of the agent
  for its owner. One owner; builders and independent reviewers on a second model.
- **Worked as written:** the proof named first; the lead rerunning every proof; a finding
  from a test slice fixed in its own change, with the finding as its test; contract first
  and receiver before sender; a tool refusing with the one thing to change.
- **Missing or wrong:**
  - nothing said how a model comes to connect one tool's result to the next call. The
    owner asked, having found it "almost magical", and wanted the answer kept;
  - "what one sample means" was three sentences where a cut's worth of method was needed:
    guards apart from quality, whose fault a failure is, stops, when a verdict goes stale;
  - planted values, and writing down what counts as a leak, were not mentioned;
  - measuring before a check was advised with no word on calibrating the measurement. The
    one built raised no false alarm and could not see most invented small numbers;
  - a field passed as it is was treated as classified. It carried text nothing had checked;
  - plans were kept in the lead's working folder, and the owner's answers to their
    questions were in no file the project owned;
  - the lead's brief for the explainer stated two things about the earlier path that the
    project's own results contradicted. A reviewer who traced every fact to its source
    caught them;
  - the skill had a place for where it was wrong, and none for what a project teaches.
- **Changed in the skill because of it:** `guarantees.md` rule 10 (new) and rules 6 and 7;
  `evidence.md`: guards, cases with steering records, proving a check can fail, whose
  fault, planted values, measuring, pass rates and qualifying; building notes kept in the
  project (`assets/building-notes.md`, `loop.md` step 8). The cut plan's place was already
  stated in `SKILL.md`; the lead had not followed it.
- **Still unproven:** a model taken through the qualifying rule with real runs; smaller
  and locally served models under it; and everything in the entry below except the
  tooling for repeated runs.

## 2026-12 · a read-only assistant for staff over a product's records · fixed in code

- **Used for:** rung 1 to rung 3 in three cuts; one owner reviewing every round; a second
  agent building the frontend from a contract.
- **Worked as written:** naming a slice's proof before building it; the lead rerunning
  every proof; contract revisions sent before a slice was finished; receiver deployed
  before sender; kept results with a ledger; blind review notes as the next round's input.
- **Missing or wrong, found when the draft skill was tested by fresh agents:**
  - a rule allowed acting on an approval relayed by another agent; the lead had done that
    once in the project;
  - fixes to what the model is told were judged on one run;
  - records written to mislead the agent were left to a late cut;
  - nothing kept tools that change data away from the model;
  - the first comparison rule read as if a prompt change could never be measured;
  - too much of the project's own shape (its gateway, data levels, order of cuts) was
    written as general.
- **Changed in the skill because of it:** all of the above, before first publication.
- **Still unproven:** starting from nothing; an already model-driven agent; agents that
  change data; repeated runs for pass rates; a reviewer other than the owner; users who
  are the public and not staff; more than one language.
