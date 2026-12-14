# Adaptive agent

A plugin for coding agents with three skills. `adaptive-agent-development-loop` has a
coding agent lead the development of an **adaptive agent**: one that works out what a
request needs, where a model decides what to do and code guarantees what must hold. The
agent can be new, can exist today as fixed flows and prepared replies, or can already be
model-driven with nobody able to show whether a change made it better.
`model-test-report` writes the report on a round of model tests: which model the agent
can be trusted with, and for what. `adaptive-agent-ui` decides what the people using the
agent see of it: its work, its controls, its stops.

## The philosophy

1. **The model directs; code guarantees.** The model decides what to read, what to say
   and what to show. Code decides what it may read or do, fills every value shown in a
   table, chart or card, bounds a turn, and says plainly when it stops.
2. **Improvement has to be visible.** Each round ends with something to look at: a row in
   a results table, a page of answers to judge without knowing which version wrote them,
   or a live answer to try.
3. **One step at a time, with its proof named first.** Each step changes one thing, says
   beforehand how anyone will know it worked, and is verified by someone other than its
   builder.

## Skills

| Skill | Use it to | Needs |
|---|---|---|
| `adaptive-agent-development-loop` | Start or continue the loop on an agent: baseline, decisions with you, small verified slices, ordered release, measuring, and findings turned into fixes | Nothing. Works alone |
| `model-test-report` | Report a qualification round: verdicts, what held, what failed and what each model could be trusted with, as a findings file, a generated report and a self-contained page with charts | Kept results of repeated runs and a qualifying rule, which the loop produces |
| `adaptive-agent-ui` | Design or review what users see: every tool call shown collapsed with its conditions, result and failure reason, consent controls tied to the tool the model chose, model-chosen views filled by code, plain stop explanations, nothing hidden leaking to the screen | Nothing. Works alone; pairs with the loop |

## How to use it

Name the skill at the start of your message, then say what you want in plain words:

| Tool | Type |
|---|---|
| OMP | `/skill:adaptive-agent-development-loop <your request>` |
| Claude Code | `/adaptive-agent-development-loop <your request>` |
| Codex | `$adaptive-agent-development-loop <your request>` |

```text
/skill:adaptive-agent-development-loop We need an assistant for our warehouse staff that can answer questions about stock. Nothing exists yet. Start by showing me what you would build first and how I will see it work.
```

```text
/adaptive-agent-development-loop Our support bot picks one of twenty canned flows. I want it to read what a question needs and answer like a person would.
```

```text
$adaptive-agent-development-loop Continue the loop in this repository. What is waiting on me?
```

```text
/skill:model-test-report The five repeats of both models are kept. Write the report for this round, for people who know the product but not the agent.
```

You can also ask without the skill name; the agent picks the skill when the request matches.

### What to expect

You stay the owner. The coding agent plans, has builder agents implement, verifies and
reports; you decide what the product does and approve anything that matters.

```text
first time     it maps what exists, restates your goal as behaviour you can check, builds a
               test suite in your users' own words, and takes a baseline
then, in rounds:
  observe      it reads the last results and your notes
  decide       it brings you the choices that are yours, each with a recommendation
  slice        it cuts the work so each piece changes one thing and has a proof
  build        one builder builds one piece
  verify       it reruns the proof itself
  release      commit, push and deploy, each on your word; when another codebase receives
               the agent's output, its side ships first
  measure      with your approval the suite runs against a real model; it builds a page of
               answers for you to judge without knowing which version wrote which
  learn        each finding becomes a fix, a new test or a recorded gap
```

What stays with you: approving every run that calls a real model, judging the review (or
naming someone who can read your users' languages), saying "commit", "push" and "deploy",
and deciding what data may reach a model.

### What it leaves in your project

So that the work survives sessions, it keeps a few files in the project, following your
project's conventions, or under `docs/agent-loop/` where there are none:

| File | Holds |
|---|---|
| State | Where the work stands, what runs where, who decides what, what waits on whom |
| Decision records | What you decided, in your words, with the reason |
| Cut plan | The current group of slices, each with its proof |
| Behaviour cases and kept results | The test conversations, and every result of a real-model run, never overwritten |
| Results ledger | One row per run and what each run showed |
| Contract | What another codebase receives, when there is one |
| Building notes | What the project taught about building the agent, each tip with what showed it |
| Model test reports | One per qualification round: your findings, and the report generated from them and the results |

Starters for each are in the loop skill's `assets/` folder; the report's are in
`model-test-report/assets/`.

## Install

The loop skill is self-contained: no installs, no network, no build step. The report
skill's page renderer needs Python 3.10 or later and nothing else.

```bash
# with the dotfiles checked out: link the plugin's skills into ~/.agents/skills
~/.dotfiles/home/.agents/plugins/install.sh adaptive-agent

# or link the skills by hand
for skill in adaptive-agent-development-loop model-test-report; do
  ln -s ~/.dotfiles/home/.agents/plugins/adaptive-agent/skills/$skill ~/.agents/skills/$skill
done

# without the dotfiles: copy the skill folders from a clone of the repository
git clone --depth 1 https://github.com/heecheon92/dotfiles /tmp/dotfiles
cp -R /tmp/dotfiles/home/.agents/plugins/adaptive-agent/skills/* ~/.agents/skills/
```

Restart skill-aware agents afterwards if they discover skills only at startup.

## What it is not

- It does not choose a framework or a model. Its design rules do imply a shape (one
  gateway, tools from declarations, presentation through a validated call), and each rule
  names the failure it prevents so it can be judged per project.
- It ships no test runner and no blind-review page. It describes what each must do and
  gives an example of the result file; the coding agent builds them in the project's own
  stack. The report skill ships a page renderer; the report's generator is built in the
  project, because it reads the project's results and applies its rule.
- It does not cover agents that change data beyond naming what must be guaranteed first.
- It is not for adding one tool, a single prompt edit, or work with nobody who can judge
  the answers.

## Where it comes from

The loop was distilled from one project: an assistant that only reads, moved from picking
prepared answers to directing its own reading and choosing tables and charts, then given a
suite that reports pass rates, tests records written to steer it and values planted to be
found, and a written rule for qualifying a model, with one owner who reviewed every
round. Creating an agent from nothing, agents that change data, and several reviewers
follow the same cycle but have not been exercised with it yet.
`references/worked-example.md` in the skill tells that project's first pass with the
product's details removed.

## Improving it

The skill is revised from use. An agent following it keeps two records in the project: a
"Notes for the skill" section in the state file, for where the skill was wrong or silent,
and building notes, for what the project taught about building the agent. The useful
ones are copied, without anything that identifies the project, into
[`FIELD-NOTES.md`](FIELD-NOTES.md), and the skill is changed from there.

Versions follow the [plugins' convention](../README.md#versions). For this plugin a minor
version is a change to the loop's steps, to what waits for the owner's word, or to the
shape of a file the loop keeps in a project; added or sharpened guidance is a patch.

## Roadmap

- A portable blind-review page generator and results summariser, standard library only,
  reading the result shape the skill describes.
- A reviewer skill for an independent pass over a cut's guarantees.
- Guarantees for agents that propose and carry out changes.
- What is learned from using the loop on a second, different agent.
