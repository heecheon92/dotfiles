# A worked example

One pass of the loop, from the project it was distilled from, with the product's details
removed and its figures rounded. Read it for what each kind of evidence caught, not as a
plan to copy. It entered as "fixed in code"; the cycle for a new or a model-driven agent
is the same from the first iteration on.

**The agent.** A read-only assistant for the staff who operate a product. A model picked
one of a set of prepared capabilities; code read the records and wrote the reply: rung 1.
The owner wanted answers like a capable general assistant's: adaptive to the question and
the conversation, with formatted text, and tables or charts where they help. That is rung
3, reached through rung 2.

**The people.** One owner, who reviewed every round. One lead.
Builders started per slice, one at a time. A second agent building the web frontend in
its own repository.

## Before any behaviour changed

| Step | What was done | What it gave |
|---|---|---|
| Map | The entry points, the router, the reads, where permission and consent were checked | Several paths existed; changes had to go to the one users were on |
| Instruments | A synthetic world, a couple of dozen conversations in the users' own language, kept results, a blind-review page | A way to show any later difference |
| Baseline and pilot | The assistant as it was, and a throwaway driver that answered the same suite by letting the model direct its reads | Two sets of answers to compare |
| First blind review | The owner judged them without being told which was which | The owner never picked the old assistant's answer, and their notes became a numbered list of requirements. The pilot had none of the product's guarantees, and prepared replies are easy to tell from written ones, so this showed what was wanted, not what was ready |
| Decisions | How much data the model may see, with off as the default; that the model directs a turn and code guarantees it | Two decision records the rest of the work cited |

## The cuts

| Cut | Built | Proof used |
|---|---|---|
| Guarantees | Tools from declarations, one gateway, a table for what the model sees | Tests; a snapshot of the old path at zero differences |
| The turn | The turn in a domain-free core, proven on a toy domain; then on the real entry point, switched by setting under a server-side limit; the suite driving the entry point; the pilot deleted | Tests, snapshot, pinned model input, real-model runs |
| Presentation | Formatted answers; default tables of what was read; a tool by which the model picks rows and a form; figures, a chart and bars filled by code; copy and paste of a row as a reference | Tests, snapshot, real-model runs, blind review, live checks |

Every slice changed one thing, was verified by the lead, and was released in order: the
contract revision to the frontend's agent, the frontend deployed first when the shape was
new, then the commit and the deploy on the owner's word.

## What each kind of evidence caught

**An independent review of the core, by a fresh agent.** Defects the tests had not found,
among them a reply cut off mid-sentence being taken as finished. All were fixed before the
turn reached the entry point.

**Real-model runs.**

- Full passes, then a run with one failure: a model call that stalled. **Transient.** The
  fix was one retry for a call that returns nothing, and nothing broader.
- The first run with tables and charts failed the same two conversations at both settings:
  - *"Pick the three I should look at first"* produced two tables, of two rows and of one.
    The model's choice was good; the three sat on two pages of a list, and the tool could
    take rows from one page only. **A gap in the code.** Fixed by letting one view draw
    rows from several pages of one list.
  - *"What is the threshold now? Just the number."* got the right number, with figure
    cards under it. **The model's judgement, led by its instructions:** three sentences
    suggested a figure for a single number and none said when not to show one. Fixed by
    stating once what a view is for and removing those sentences.
- The rerun passed everything. The ledger says that this was one sample, so the second fix
  was shown to work once. Repeating the affected cases would have said more for little
  cost; that habit is in this skill because it was missing there.

**Live checks on a real system, by the frontend's agent.** Four things no test had shown:

- the model tried to chart an empty count and was refused, leaving a failed step on screen;
- it called the presentation tool four times for one chart, because the acceptance did not
  say the choice was settled;
- it wrote "the first area had the most" without naming the area, because "do not retype
  shown rows" read as a ban on naming them;
- a neutral caption was drawn in the box meant for limitations, because the contract had
  no role for a note.

Each was fixed for its class: what an empty result tells the model, what an acceptance
says, one reworded instruction, one new role in the contract.

**The owner using it.**

- An answer named three records and showed three rows, two of them nearly identical, with
  nothing to match one to the other. That became the record's identifier in the row and a
  copy control on it.
- The owner asked a question where the assistant was switched off, got a stock reply, and
  could not tell why. That became a line saying it is off and where to turn it on. The
  owner had set that default themselves.
- A caption gave a count slightly lower than what had been read. Fixed, because a number
  on screen that is a little wrong costs trust in the ones that are right.

**Blind reviews of two data settings.** In one run the setting that shares less was picked
far more often; in the next, the other was; most conversations were judged similar both
times. Reading: with people replaced by labels the model wrote about as well as with
masked names, which supports recommending the setting that shares less. The notes gave the
next iteration: do not repeat a view already shown, keep a count in the text equal to the
rows under it, one format for identifiers, fewer quotation marks, and two ideas for later.

## What the pass showed, and did not

From a first real-model run to charts chosen by the model: three cuts of roughly eight
slices each, half a dozen kept runs and a handful of blind reviews.

Not shown by this pass: how often each behaviour holds over repeated runs, how other model
tiers do, and how the agent handles records written to mislead it. Those were left for a
later cut, which is later than this skill now recommends for the last of them.
