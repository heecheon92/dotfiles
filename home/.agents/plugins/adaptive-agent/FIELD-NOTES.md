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
