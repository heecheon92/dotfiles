# Structure

How the page, the collection and a single walkthrough are laid out. The layout is the same for every
subject so that the reader learns the interface once and then spends attention on the idea.

This file describes the step story on the isometric stage, the `story` template: its page,
its arcs and its controls. `templates.md` holds the contracts between the shell, a template
and a stage. A few rules here hold for any template: the question stated in the header,
a link to every state, keyboard control, the sheet, and state drawn on the picture.

The `tables` template is a step story too, with the same header, explanation, goals,
sources and keys, on a different picture: a flat board of tables and an app screen, with a
code card and a result card under it and a one-line step strip. Its page and data are in
`tables-schema.md`. Choose it when the thing that moves is rows: a query and its result, a
join, a write that changes what a screen shows. Choose `story` when the question is why a
system behaves as it does: who talks to whom, where the time goes, what breaks.

The colours are a third thing, chosen apart from the template: a colour scheme (`"scheme"`).
Any scheme goes with any template, and a collection may mix both. `catalogue.md` lists the
templates, the components of each stage and the schemes.

## The four regions

```
┌──────────────┬──────────────────────────────────┬───────────────┐
│ collection   │ title · question · summary       │ n / N  chapter│
│ map          ├──────────────────────────────────┤ step title    │
│              │ running numbers                  │ two short     │
│ sections     │                                  │ paragraphs    │
│ walkthroughs │            STAGE                 │ try it        │
│ progress     │   one scene that changes         │ one callout   │
│              │                                  │ what changed  │
│              │                                  │ [Back] [Next:…]│
│              │ legend                           ├───────────────┤
│              ├──────────────────────────────────┤ what you'll   │
│              │ ①──②──③──④──⑤  step strip        │ learn ☑ ☑ ☐   │
│              │                                  │ ▸ sources     │
└──────────────┴──────────────────────────────────┴───────────────┘
```

| Region | Job | Share of width | Rules |
|---|---|---|---|
| Stage | Show the thing | about 60%, the largest | One scene. It changes; it is never replaced by a different picture mid-walkthrough |
| Explanation | Say what the stage is showing now | a pane beside the picture, about a third of the stage card | Narrow on purpose, so text cannot grow |
| Sequence | Show where you are and how much is left | a strip | Every step has a 1–2 word name; any step is one click away |
| Collection map | Show the whole subject and progress | about 17%, collapsible | Sections of 2–11 walkthroughs, counts like `1/3` |

The explanation sits inside the stage card, as a pane floating over the right of the stage,
so the words are next to the picture they describe and the reader's eyes do not cross the
page. Beside the picture, the step's text sits in a slot as tall as the walkthrough's longest
step, so the pane keeps one size and Back and Next stay in one place from step to step; a
try's options and verdict are left out of that height, so on a try step they may push them
down. The picture is framed in the room beside the pane and never runs under it. On a desktop
the page is an app shell that fills the whole window: the stage takes all spare room and
scales its scene up with it, and the pane scrolls inside itself when a step is long, with
Back and Next kept at its bottom edge, so the page itself never scrolls. On a narrow screen
the pane cannot float: the explanation follows the picture inside the same card, then the
sequence; the page scrolls normally, Back and Next stay at the bottom of the screen while
the explanation is read, and the collection map collapses. Goals and sources are collapsed
lists at the end of the pane, so a step's own text comes first.

With `"explain": "side"` (`walkthrough-schema.md`) the explanation is instead a column of three
cards beside the stage card: the step with Back and Next, the running numbers as rows with
the ones the step changed tinted, and the goals and sources. Each card keeps its size from
step to step, and opening the goals or the sources never shrinks the step card: the open list
scrolls inside its own card. On a desktop the column fills the height beside the stage and the step card
scrolls inside itself when the window is short; on a narrow screen the cards follow the
stage card. Use it when the numbers matter as much as the picture, or when a reader should
be able to keep the picture whole; the default suits most walkthroughs.

The stage is not the place for paragraphs, and the explanation pane is never the place for
the picture. The one exception on the stage is a bubble: a single short note beside the
object a step is about (`walkthrough-schema.md`, "Bubble"). If a step needs a third
paragraph, it is two steps.

## Four walkthrough families

Pick the family from what is being explained, before writing anything. A family is a kind
of subject, not a template: the engine draws the story family, and a trace or a procedure
when it is told as steps. The other layouts below are for stages you build yourself.

| Family | Use when the subject is | The stage shows | Reader's action | Example |
|---|---|---|---|---|
| Story | a system that behaves over time; a design decision; a failure | nodes and messages; the scene grows step by step | Next / Back; choose a value on a try step | how a page load spends its time |
| Object lab | a thing with parts and a few knobs | the object itself, parts labelled, live readings | click a part, pick a value | an LED and a resistor on a breadboard |
| Trace | a real artefact with layers (a packet, a log line, a request, a file) | the artefact travelling, then opened up | play, step, click to drill down | a TLS handshake, message by message |
| Procedure | a physical or manual skill | the workspace filling up as you go | Next; sub-steps tick off | laying and lighting a campfire |

A subject can use two families in sequence (an object lab to meet the parts, then a story
that uses them). Do not mix two families inside one walkthrough.

## Story walkthrough

- The header states the question the walkthrough answers; the recap answers it with a number.
- 8–14 steps (8–15 minutes when the collection is teaching material); about 11 is typical.
- Step 1 is `problem` or `setup`, half and half. The last step is always `recap`.
- In between, problem and solution alternate. Typical arcs:
  - `problem → technique ×4 → solution → technique → problem → problem → recap`
  - `setup → problem → solution → technique → problem → solution → insight → recap`
- After the main idea works, show the contrast: too little and too much of one variable,
  as 1–2 `Case:` steps or as a try step where the reader chooses the value (at most two
  try steps; `techniques.md`, "Letting the reader try").
- Step 1 shows one or two objects. Each later step adds at most one or two more.
- Running numbers (above the stage, or in the numbers card with `"side"`) start empty and fill in only when the stage has earned them.
- Every step after the first has a "what changed" list.

Chapter meanings:

| Chapter | The step does this |
|---|---|
| `setup` | Puts the starting situation on the stage, with numbers |
| `problem` | Shows something going wrong, or a need the current picture cannot meet |
| `technique` | Adds one mechanism and shows it working |
| `solution` | Shows the problem from earlier now resolved, with the new number |
| `insight` | Steps back: what the last few steps mean in general |
| `tradeoff` | Shows what the solution costs |
| `recap` | Result in numbers, 3–5 takeaways, pointer to the next walkthrough |

## Object lab walkthrough

- The object sits in the centre, drawn as itself, with 3–6 callouts anchored to its parts.
- Right panel has tabs ordered from plain to formal: Overview → Components → Circuit/Diagram → Maths.
  A reader who stops at the first tab still gets the idea.
- Overview is a heading, a two-sentence lede and exactly three bullets: the idea, then two
  things to click.
- Interaction is clicking a highlighted part and choosing from 2–5 preset values. No free input.
  A reset is always visible.
- Every view of the object (3D scene, schematic, formula, chart, reading) is bound to the same
  state and updates together.
- Where the object runs code, show the code, a run button and a log of what the code did in
  plain events (`D13 → HIGH`).

## Trace walkthrough

- Left: the catalogue (protocols, formats) with the phases of the selected one, 4–6 phases.
- Stage: a topology view and a sequence view of the same exchange, switchable.
- Below the stage: the table of messages as they are sent, one row per message.
- Clicking a row opens the artefact: a coloured bar showing its layers by size, then each
  field with value and a one-line note, then the raw bytes with the same colours.
- Depth is five levels (subject → phase → message → field → bytes). Each level is complete;
  nobody is forced to the next one.
- Say what was left out, on the screen ("data ACKs omitted", "example values differ per capture").

## Procedure walkthrough

- 4–8 stages, each with 3–4 imperative sub-steps that tick off.
- The scene accumulates: materials from stage 1 are still lying there in stage 6.
- Tabs: How (the sub-steps), Why (reasons), Tips (mistakes and safety).
- The last stage finishes the job safely, not at the exciting part (put the fire out).

## Collection

- For an ordered collection, aim for 5–9 sections and order walkthroughs so each needs only
  earlier ones. Name sections with one or two words.
- In an ordered collection, each walkthrough's recap points to the next walkthrough by name
  and says what question it answers.
- Walkthroughs refer to each other in passing ("see the Indexes lesson") instead of re-explaining.
- Use the same example world throughout (the same shop, the same laptop and router, the same
  names Alice and Bob) so that later walkthroughs start with a familiar picture.
- Show the step count before the reader starts. When the collection is teaching material,
  also show time and level when they apply and tie "what you'll learn" goals to the steps.
- Progress is stored locally; no account. Every step has its own link.

See [collection.md](collection.md) for the folder layout and shell.

## Navigation and controls

| Control | Behaviour |
|---|---|
| Next button | Labelled with the next step's short name: `Next: Find address` |
| Keys | ← → step, R replay, Space pause. On a try step also `1`–`5` choose an option and `0` resets. Shown as a one-line hint under the buttons. `+` and `-` zoom and `F` fits the scene; the zoom buttons' tooltips name these keys, the hint does not |
| Step strip | Click any dot to jump. Try steps are marked |
| Zoom out, zoom in, fit / replay / pause / speed | Always on the stage, top right, outside the picture so they never cover it |
| Zoom and pan | The reader's own view on top of the author's framing, from 0.5× to 4×, where 1× is that framing. Zooming out past 1× shows the scene smaller with room around it; the zoom buttons and keys stop on 1× on the way, and Fit returns to it. The wheel zooms toward the pointer where the page does not scroll (the desktop layout); where it scrolls, the wheel scrolls the page and only Ctrl/⌘ + wheel or a trackpad pinch zooms. Two-finger pinch on touch screens. Drag pans (one finger only while zoomed in, so at 1× a finger still scrolls); the centre of the view stays over the scene. Double-click or double-tap an object to centre it at 2× or more; on empty floor to fit again. The view returns to the author's framing on every step change, on Replay and when the layout changes; choosing a try option keeps it |
| Tracing | Pointing at an object keeps it, its links in this scene and the objects at their other ends at full strength and dims the rest of the scene; pointing at a link or its label keeps the link, its dots and its two ends. Tab reaches each object in the order the step lists them, with the same trace and a focus ring; Escape clears it. On touch screens a tap traces and a tap on the floor clears. The trace ends on a step change and on Replay, and on a try option only if its object is no longer shown |
| Try it | On a try step: option buttons, Reset and the verdict, after the body. In a pane that scrolls, the options are brought into view when the step opens and the verdict when an option is chosen |
| Sources | A collapsed list under the goals, which are collapsed too: where the facts and numbers come from |
| Deep link | `#/<walkthrough-id>/<step>` |
| Sheet | `#/<walkthrough-id>/sheet`: every step and try option as stills, with the automatic checks. For authors and reviewers; not linked from the page (`walkthrough-schema.md`, "The sheet") |
| Search | Across walkthroughs and terms, ⌘K |
| Language | In the header |
| Theme | One button that steps through light, dark and system; the new theme spreads from the button. Top right of a single page; in the map and the top bar of a collection. The choice is kept in the browser |

## Visual language

- One illustration style for everything: objects drawn as themselves in soft colours with a
  dark ink outline and a soft shadow, seen from a fixed three-quarter angle, never photographic.
  `visual-craft.md` describes how that style is built and animated.
- A warm, quiet background. Strong colour only where it carries meaning.
- Colour is a code that stays fixed for the whole collection: one colour per kind of node, one per
  kind of message, green/amber/red for fine/changed/broken.
- Labels sit on the object they name, as pills. Values that changed are tinted.
- One thing is highlighted per step: what changed.
- Motion shows cause: a dot travels from sender to receiver; a counter flashes when its value
  changes. Nothing moves for decoration, and things that did not change do not move.
