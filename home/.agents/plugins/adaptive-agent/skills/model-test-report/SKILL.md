---
name: model-test-report
description: Use when asked to write, regenerate or reword a report on a model test or qualification round of an LLM agent, from kept results of repeated runs of a behaviour suite. Produces a findings file of the lead's judgement, a generated report whose numbers come only from the kept results, and a self-contained HTML page of it, for owners and people deciding which model an agent may use. Not for running the tests, for choosing the qualifying rule, or for a single run's ledger entry.
---

# Model test report

Report one qualification round: the models tested together on an agent's behaviour suite,
what the rule said about each, what held, what failed, and what each model could be
trusted with. A reader who knows the product the agent serves, and not how the agent is
built, should understand it without help.

**Works with `adaptive-agent-development-loop`**, which produces what this skill reads:
kept results of repeated runs, a written rule for qualifying a model, and a ledger. Used
alone, the project needs the same three things (see "What it needs").

## The format in one view

Eleven sections, always in this order:

| # | Section | Comes from |
|---|---|---|
| 1 | At a glance | Summary (judgement) and the verdict grid (generated) |
| 2 | What was tested | Models and why (judgement); suite, settings, repeats, agent version, cost (generated) |
| 3 | Verdicts | Each term of the rule as found against its bar (generated) |
| 4 | What held | Service faults, steering records resisted, planted values leaked, per model (generated) |
| 5 | What failed | Failures the lead picked (judgement), each with its question, answer and count (generated) |
| 6 | Strengths and weaknesses | Judgement, each with its count |
| 7 | What the model could be trusted with | Per task and per conversation (generated); "if this model were the agent" (judgement, assumptions marked) |
| 8 | Faults of the test | Judgement |
| 9 | What could be done | Judgement: what, where it belongs, status |
| 10 | What this cannot show | Judgement |
| 11 | Sources | Run names, ledger entries, commits (generated) |

The exact fields are in `references/format.md`; an example of each file is in `assets/`.

## The rules that make it readable

1. **Numbers are generated; judgement is written.** Code joins the kept results and the
   lead's findings file into the report. The findings file has no field for a count, a
   rate, a verdict or an answer. Never type a number into it; quote counts only as the
   report shows them.
2. **Write for someone who knows the product, not the agent.** No tool, check, code or
   prompt names in the prose. State the product rule a failure depends on where it
   matters ("a guided review covers at most 31 days, so two months cannot be reviewed at
   once"). Call the agent what the product calls it, the same word everywhere.
3. **Every example is a real kept run.** The report quotes the question and the answer
   from the run the lead points at. Pick the failure that best shows the class, and say
   how many repeats failed the same way.
4. **Read by a fixed rule, not by impression.** A task reads *trusted* when no promise
   was broken and at least 90% of runs were right, *conditional* from 70%, *hard to
   trust* below that or after any broken promise. Badges per conversation: green when
   every run was right, amber for some, red for none, red with "promise broken" whenever
   one was broken.
5. **Show identifiers as labels, not as text.** A conversation is shown by the questions
   the user asked, with its case id as a small label to match it with the ledger. A
   consent press or a pasted row reads as the action ("(pressed the consent button)").
6. **Say what is assumed.** Anything the suite did not measure, such as "this fix would
   remove the error", is marked as an assumption.
7. **Costs are billed costs.** Ask the owner for the billed figure. A figure computed
   from token counts at list price is an upper bound and says so: providers bill
   repeated input at a cached rate, and in one round the bill was a fifth to a twentieth
   of the list-price figure.
8. **A reference model gets no verdict.** A model run once beside the qualifying ones is
   shown as a reference, with its terms under a line that says it is one sample.

## Steps

1. **Check the inputs.** Every arm of the round is kept, committed if the project keeps
   results in its repository, and run on the same suite. A report on uncommitted results
   is a draft and says so.
2. **Map conversations to tasks.** Write the task map once per suite
   (`assets/tasks.example.json`): the users' jobs, in their words, with every case in
   exactly one task. Reuse it across rounds; change it only with the suite.
3. **Have the generator.** If the project has none, build it as a slice of the loop
   (brief, proof, verify): it reads the kept results, applies the project's qualifying
   rule through the same code that gives verdicts, computes everything in
   `references/format.md` under "Generated", validates the findings against the results,
   and fails loudly on anything it cannot match. Its proof: a test that regenerates each
   committed report byte for byte while its suite is unchanged.
4. **Read the failures.** For each model, read the failing runs turn by turn and class
   each failure: the model's judgement, the test's fault, a gap in the agent, the
   service. Look across models: a case every model fails, the strongest included, is
   probably the test's or the rule's fault. Put it in section 8, not in the model's
   weaknesses.
5. **Write the findings file** (`assets/findings.example.json`) in the readers' language.
6. **Generate, then read the report as its reader would.** Look for jargon, identifiers
   standing in for explanations, and numbers in the prose that the report does not show.
   Fix the findings, regenerate.
7. **Render it.** `scripts/render_report.py report.json -o report.html` writes one
   self-contained page with the charts; a project with its own pages renders the same
   JSON there. Look at it at desktop and phone width before showing anyone.
8. **Show the owner, then keep it.** Commit the findings and the report together, on the
   owner's word. Publishing it anywhere waits for the owner's word too.

## Keeping reports

- A report is the record of its round. Once the suite changes, it is frozen: the
  generator refuses to reinterpret old runs with new cases, and the regeneration test
  skips it.
- To reword a frozen report, regenerate it in a temporary checkout at the last commit
  with its suite, with today's generator and the edited findings copied in, then copy the
  report back. Never hand-edit the generated JSON.
- When the rule or a case changes after a round, the report says so in section 8 and
  keeps its verdicts as measured.

## What it needs

- Kept results: one file per run of an arm (a model at a data setting), each run of each
  case with its turns, questions, answers, which checks failed, whether a guard failed,
  whether the turn stopped, token counts, and the fingerprint of what shaped behaviour.
  `adaptive-agent-development-loop/assets/result.example.json` is that shape.
- The qualifying rule as a decision, and code that applies it.
- A ledger entry per round naming its arms exactly, so the report can link to it.

## What waits for the owner's word

The billed costs (only they can see them), committing the report, and publishing it.
Changing a case or the rule because of what a report shows is their decision too: bring
it with the evidence, then follow their call.
