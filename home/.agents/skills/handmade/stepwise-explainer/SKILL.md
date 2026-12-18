---
name: stepwise-explainer
description: Use when asked to explain something step by step, or to show how a new system differs from one the person already knows, and a quick lightweight visual will help. Produces one small self-contained HTML page from a template. By default (or with --motion) it is a moving picture, the actors as nodes, each step's message travelling along a wire, hidden state filling up as bars, the two flows side by side with autoplay, plus the text and JSON each step sends; with --diagram it is the sequence-diagram click-through (actors as columns, one arrow per step, a state panel). Or the same structure as a numbered list in chat. Not for one-line answers, reference docs, or large illustrated walkthrough collections.
---

# Stepwise explainer

Build a single self-contained HTML page that lets a person walk through a process one step at a time: fixed actors, one event per step, the concrete data for that step, and a running record of state that is normally invisible. A second flow shows the same scenario in a system the person already knows, so the new idea appears as the few steps that differ.

## Modes

| Invocation | Template | What the reader sees |
|---|---|---|
| `stepwise-explainer` or `--motion` (default) | [`assets/template-motion.html`](assets/template-motion.html) | The familiar flow and the new flow **side by side**, as moving pictures. Actors are nodes; each step a packet of icons travels along the lit wire; the actors that hold hidden state are cards whose bars fill as they read; the step that matters rings both pictures. Under each picture: who sends to whom, the title, a sentence or two, each item that travels and the real message (JSON). Play / pause, a first-step button, arrow keys (Home and End jump to the ends), and a folded list of all steps. |
| `--diagram` | [`assets/template.html`](assets/template.html) | One flow at a time as a sequence diagram (actors as columns, one arrow per step) with the message and a state panel beside it; tabs switch flows. Use it when the reader wants to scan the whole sequence at once, the page will be printed, or motion is unwanted. |

Both templates read **the same data block**, so a page can be switched between modes by copying the block. Without a flag, build the motion page.

The format is not what makes this work. The presentation rules below are. A page that breaks them is as hard to follow as a wall of text.

## When to use

- The person asked how something works and it involves three or more actors, or several ordered steps.
- The person wants to know how a new thing differs from one they already understand.
- A first explanation in prose, tables, or code did not land.
- The key idea is about state nobody sees directly: what a model has read, what a transaction has committed, which process holds a resource.

Do not use it for a definition, a single-step answer, a list of options, or reference material. Answer those in chat. Do not use it to deliver a complete solution to an exercise the person is meant to write themselves.

For a short flow with two actors, write the same structure in chat instead: a numbered list where each item is `sender → receiver`, the data, a one-line reason, and the state so far.

## Presentation rules

1. **Start from what the person already understands.** Use the neighbouring idea they named, and the way they said they learned it. If they understood tool calling by reading model responses, show model responses.
2. **One tiny concrete scenario, used throughout.** Real values, not placeholders. If the simplest scenario cannot show why the idea exists, change it as little as possible (three cities instead of one).
3. **Fixed actors.** Three to five, named in the person's words. Every step says who acts.
4. **One event per step.** Each step has a sender and receiver (or one actor working alone), the actual data, and one plain sentence saying why it happens. Never merge several events into one step.
5. **Known flow first, new flow second, same scenario.** Where a step is identical, say so in its text. In motion mode the two flows run side by side, step by step: where one flow has no counterpart for a step, put `{ gap: "why there is no such step here" }` in it so the rows line up and the reader sees one side idle while the other moves.
6. **Make hidden state visible.** Pick the one or two pieces of state the idea is really about and record what each step adds.
7. **Name the step that matters.** Exactly one step per flow should say, in its text, that it is the point of the whole thing, and carry `key: "the question it answers"` so motion mode rings both pictures there.
8. **Put the punchline in the picture (motion).** Choose the bucket that shows the difference (what the model has read, what is held where) and make it a card on its actor's lane by giving the bucket the lane's `id`. The frame at the key step should show the difference without reading a word: one card fills, the other stays thin. Arrows and hop counts rarely carry it on their own.
9. **Show what is sent, not only that something moved (motion).** Each step keeps its title, one or two sentences, `items` for the things that travel (they become the packet's icons), and the real message as `payload`. An icon-only picture is too terse; a wall of text under it is too long.
10. **Leave the rest out.** Variants, vendor differences, benchmarks, caveats, and library code belong in the chat afterwards, or in at most a couple of footnotes.

## Build the page

1. Pick the mode (motion unless `--diagram` was asked for) and decide the output path: the location the person named, or the project's existing place for generated artifacts. Do not write into a repository or directory that is meant to stay read-only or holds only reference material. If there is no obvious place, ask.
2. Copy the mode's template ([`template-motion.html`](assets/template-motion.html) or [`template.html`](assets/template.html)) to that path with a descriptive file name. Never edit a template in place.
3. Replace the contents of the `<script id="explainer-data">` block. Leave the engine script and the styles alone. The template ships with a complete worked example (basic tool calling versus programmatic tool calling); read it as the reference for tone and granularity, then overwrite it.
4. Open the page and click through every step of every flow before showing it. Check that each arrow points the right way, no label overlaps a neighbour, and the state changes on the steps you intended. In motion mode a final screenshot proves nothing: look at frames mid-travel (about 250 ms after a step) and settled (about 1.5 s), at the key step and the last one, in light and dark, at phone width, and once with reduced motion (no travel, no Play button, every step still correct). The key-step frame alone should show the difference.
5. Tell the person the file path, how many steps each flow has, and which step to look at closely. State plainly what is simulated or approximate.

The page needs no network access, build step, or dependency. It follows the reader's light or dark setting, and motion mode honours reduced motion.

## Data block reference

```js
const EXPLAINER = {
  eyebrow: "short category line",            // optional
  title: "The question this page answers",
  lede: "The scenario, in one or two sentences.",
  simulation: "Simulation: messages are hand-written, not captured from a real run.",  // omit only for real captured data

  lanes: [                                    // actors, left to right; 2 to 5
    { id: "app", name: "Your app", sub: "agent runtime",
      icon: "app",                              // motion, optional: user | app | model | box | server | db (else the initial)
      card: true },                             // motion, optional: draw as a card even in a flow that leaves it unused
  ],

  flows: [                                    // one or more; first = the familiar one
    {
      id: "basic",                            // used in element ids
      tab: "Tab label",
      unused: ["box"],                        // optional: lanes to grey out in this flow
      buckets: [                              // optional: running state panels
        // In motion mode a bucket whose id is a lane id is drawn as that lane's card with a filling bar;
        // other buckets are bars under the picture.
        { id: "model", title: "What the model has read so far", tag: "optional short tag" },
      ],
      steps: [
        // a message between two actors
        { from: "app", to: "model", label: "short arrow label",
          title: "What happens", body: "One or two plain sentences.",
          cap: "Caption for the data", payload: `the concrete data`,      // optional
          adds: { model: [{ label: "User question", size: 1, tone: "warn" }] },  // optional
          items: [{ kind: "question", label: "User question", detail: "optional second line", tone: "warn" }],  // motion, optional
          key: "Who reads the tool results?" },   // optional: the step that matters
        // one actor working alone
        { self: "app", label: "run get_weather × 3", title: "...", body: "..." },
        // motion: this flow has no step here; keeps the two flows aligned (the diagram view skips it)
        { gap: "No such step here: the model already asked for the tool itself." },
      ],
    },
  ],

  stateNote: "What the bars mean, and that they are illustrative.",   // optional
  toneLabels: { base: "read so far", warn: "full tool result", good: "short output" },  // motion legend, optional
  ui: { next: "다음 단계 →", play: "▶ 자동 재생", step: "{n} / {N}단계" },  // motion: UI words for a non-English page, optional
  summary: { title: "...", columns: ["", "A", "B"], rows: [["row label", "a", "b"]], note: "..." },  // optional
  notes: ["Footnote: limits, approximations, sources."],              // optional
};
```

- `title`, `lede`, `body`, summary cells, `summary.note`, and `notes` accept `` `code` `` and `**bold**`. Everything is inserted as text, so HTML tags are shown literally.
- `payload` is shown verbatim in a monospace block. Use a template literal. Abbreviate with `...` instead of pasting long data.
- `adds` keys are bucket ids. `size` is 1 to 5 and sets the bar length. `tone` is `"warn"` for the cost you want noticed, `"good"` for the saving, or omitted.
- `label` is drawn on the arrow (diagram) or the packet (motion) and cannot wrap. Keep it under about 28 characters.
- `items[].kind` picks the packet icon: `question`, `doc`, `call`, `result`, `code`, `output`, `answer`, or `data` (default). `tone: "warn"` marks the costly thing in amber. The legend lists only the icons and bar colours the page uses.
- `ui` keys (motion): `first`, `back`, `next`, `restart`, `play`, `pause`, `step` (`{n}`, `{N}`), `hint`, `noStep`, `inside` (`{a}`), `table`, `notUsed`, and `kinds` to rename icon labels. Set `<html lang>` to the page's language.
- With three or more flows, motion mode compares the first flow with the one chosen in its tabs.

## Limits to respect

- **Bars share one scale** across every flow and bucket on the page, so two cards can be compared directly. Do not print sums of `size` as if they were token counts.
- **Keep flows short, but do not cap them.** Aim for 6 to 12 steps per flow; more than that often means the scenario is too big or two ideas are being explained at once. This is a recommendation, not a limit: the page accepts any number of steps, so never merge or drop real events to fit a number.
- **Do not invent data.** Take message shapes and field names from documentation or real output. Where you are unsure of a shape, say so in `notes`.
- **Label simulations.** Hand-written messages are a simulation and must say so. Bars are illustrative unless you measured them.
- **Check understanding afterwards.** Ask the person to retell the flow or predict a changed case. If the page did not land, change the starting point or shrink the scenario; do not add detail.
