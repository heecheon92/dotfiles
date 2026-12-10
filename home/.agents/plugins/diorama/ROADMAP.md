# Diorama roadmap

This file is the one place that records what is planned, in progress and done for the
Diorama plugin. Other documents describe how Diorama behaves now; none of them tracks status.

For examples of the reader interactions behind these proposals, see [Template references](TEMPLATE-REFERENCES.md).

## Status legend

```md
- [ ] **Proposed:** intended but not implemented.
- [ ] **Active:** explicitly authorized work is underway.
- [ ] **Deferred:** waiting on a named decision, environment or dependency.
- [x] **Shipped:** behaviour that exists in this repository and was verified.
- [x] ~~Item~~ — **Canceled:** reason.
- [x] ~~Item~~ — **Superseded:** reason; replaced by link.
```

Each initiative has exactly one status marker, on its heading line under "Initiative
details" while it is open and in the "Shipped index" once it is done. The acceptance boxes
inside an initiative track its parts; they are not separate statuses.

## Roadmap maintenance policy

- Change an initiative's status here in the same change that changes the behaviour.
- An initiative is **Shipped** only when every acceptance box is ticked, the reference
  documents and READMEs describe the new behaviour, `python3 tools/build-single.py --check`
  passes, and the result was opened in a browser.
- When an initiative ships, move its detail to `docs/completed/<initiative-slug>.md`
  (delivered scope, decisions, how it was verified, known limits) and leave one checked line
  in the "Shipped index" that links to it. Do not delete detail before that record exists.
- Current behaviour belongs in `skills/diorama-maker/references/` and the READMEs, not here.
- Ideas nobody has agreed to build are not initiatives. They go under "Collected for later".
- Versions: a **patch** version for anything that leaves existing walkthroughs and
  collections working and looking the same without an edit. That covers fixes, a new
  template, stage, component or colour scheme, a new optional data field, and additions to
  the shell or to a contract in `references/templates.md`. A **minor** version only when
  something existing has to change or visibly changes: a walkthrough or `collection.js`
  that was valid needs an edit, a template or stage written to the old contract stops
  working, or the default look or behaviour of a shipped page changes. Decided by the owner
  on 2026-12-11; it replaces the rule of 2026-11-20, under which any change to the shell, a
  contract or the data format was a minor version.

## Current honest status

> Diorama 0.4.0 draws walkthrough step stories on an illustrated isometric stage, with a
> question, a sources list, try steps, a review sheet and automatic checks. The engine is
> split into a shell, a stage and a template so that templates can be added, and that split
> is verified to leave every page of the shipped examples unchanged; until 0.8.1 the step
> story was the only template. The reader can zoom and pan the stage and trace connections by
> pointing at an object or a link; both were built and verified by an agent in Chromium on
> a locked screen at about 30 frames a second, and wait for the owner's check at full frame
> rate before they count as shipped. None of 0.3.0 or 0.4.0 is committed yet. Engine 0.5.0
> adds a theme button (light, dark, system) to every page; an agent built and checked it in
> Chromium, and it waits for the owner's check of the animation. Engine 0.6.0 moves the
> explanation into the stage card as a pane beside the picture and adds an optional bubble, a
> short note beside one object; an agent built and checked both in Chromium, and they wait for
> the owner's check. Engine 0.7.0 holds Back and Next in one place from step to step and
> brings back the explanation beside the stage card as an option, `"explain": "side"`; an
> agent built and checked it in Chromium, and it waits for the owner's check. Engine 0.8.0
> lets a walkthrough show what each object is doing (seven looping motions and a one-time
> shake), draw people as illustrated figures, an attacker or a bot, add buildings, send packets
> drawn as objects with a travelling label, put a badge on a link and draw a link as under
> attack or as an encrypted tunnel, all through new optional data fields, and adds four small
> motions to the page around the stage; an agent built and checked them in Chromium at about
> 30 frames a second, and they wait for the owner's check. Engine 0.8.1 (not committed) adds a second
> template, `tables`: a step story on a new flat board of tables, code and an app screen,
> with a code card and a result card beside it, a starter page and one example; an agent
> built and checked it in Chromium at about 30 frames a second, the three story examples are
> verified unchanged, and it waits for the owner's check of the drawings, the layout and the
> motion. It also adds named colour schemes, chosen per walkthrough or per collection and
> independent of the template: `paper`, the look so far, and one new scheme, `clay`, with a
> maintainer check that every scheme is complete and keeps text at 4.5:1; an agent checked
> all four template and scheme combinations in both themes in Chromium, pages with no scheme
> are verified unchanged, and the scheme waits for the owner's eye. Initiative 7 asks for two
> schemes besides the default and a catalog page; there is one and no page. A reference,
> `catalogue.md`, lists the templates, stage components and schemes to mix from, and the
> maker, planner and reviewer treat template and scheme as separate choices; the
> full "choose a template" workflow (initiative 9) and the trace template (initiative 10)
> are still to do. The planner and reviewer skills have still not been run end to end by an
> agent on a real collection.

## Milestone summary

### Active

- [Move the camera](#1-move-the-camera)
- [Hover to trace](#2-hover-to-trace)
- [Separate the shell from the template](#5-separate-the-shell-from-the-template)
- [Explanation beside the picture](#11-explanation-beside-the-picture)
- [Motion and components on the stage](#12-motion-and-components-on-the-stage)
- [The tables template](#13-the-tables-template)
- [Colour schemes](#7-colour-schemes)

### Proposed

- [Click an object to inspect it](#3-click-an-object-to-inspect-it)
- [Click the object to try a value](#4-click-the-object-to-try-a-value)
- [Component registry and catalog page](#6-component-registry-and-catalog-page)
- [A 3D scene stage](#8-a-3d-scene-stage)
- [Choosing a template: named, suggested or decided](#9-choosing-a-template-named-suggested-or-decided)
- [The trace template](#10-the-trace-template)

### Deferred

None.

### Shipped

See the [Shipped index](#shipped-index).

## Near-term recommended sequence

1. Move the camera and hover to trace, together, as engine 0.3.0. Neither changes the data
   format, so every existing walkthrough gains them.
2. Click an object to inspect it. It reuses the pointer handling and the object highlight
   from step 1 and adds one optional field per node.
3. Click the object to try a value. It builds on the inspect interaction and on try steps.
4. Separate the shell from the template. Built as engine 0.4.0; everything in the
   collection plan below depends on it.
5. The trace template, the second format. The owner chose it on 2026-11-20. (The tables
   template, in engine 0.8.1, is a second template but not a second format: it is a
   step story on another stage.) It does not
   need the two click interactions above, so it can go ahead of them if that is preferred.
6. Choosing a template, in the skills, once the trace template exists.
7. Component registry and catalog page, then colour schemes. Neither needs a dependency.
8. A 3D scene stage, for the templates that need one.

## Initiative details

Theme for initiatives 1–4: **make the stage itself respond**, so a reader can explore the
picture and not only step through it. Rules that hold for each of them:

- Every pointer action has a keyboard equivalent and works by touch.
- The author's framing is the default; whatever the reader changes is temporary.
- Nothing here adds a dependency, a network request or a build step.
- The review sheet stays a page of stills and gains no interaction.
- Rotation is out of scope: the stage is a drawn 2D picture.

### 1. Move the camera

- [ ] **Active:** the reader can zoom and pan the stage and return to the author's framing.

Why: on a busy scene, or on a small window, labels are small and the reader cannot get
closer. The reference sites all let the reader zoom and pan.

Scope:

- Zoom toward the pointer with the wheel or a pinch; zoom with on-stage buttons and keys.
- Pan by dragging, and by two-finger drag on touch.
- Double-click an object to zoom to it; double-click empty floor to fit the scene again.
- A fit control that returns to the author's framing.
- The reader's view resets when the step changes.

Data format: no change.

Acceptance:

- [x] Wheel and pinch zoom toward the pointer, within fixed limits, in the single page and in a collection.
- [x] Dragging pans, clamped so the scene cannot be lost off-stage.
- [x] Double-click on an object zooms to it; double-click on empty floor fits.
- [x] On-stage zoom in, zoom out and fit controls, each with a key.
- [x] The reader can zoom out past the starting view, to 0.5× (engine 0.6.0, asked for by the owner on 2026-11-26). The buttons and keys stop on 1× on the way; Fit returns to 1×.
- [x] Changing step, replaying, and choosing a try option behave as before; the view returns to the author's framing on a step change.
- [x] On a page that scrolls (narrow layout), the wheel still scrolls the page unless the reader asks to zoom.
- [x] Reduced motion: the view changes without easing.
- [x] No leaked listeners or animation loops after switching walkthroughs ten times.
- [x] `structure.md`, `collection.md` and both READMEs describe the controls.

Built in engine 0.3.0. Remaining before this is marked shipped:

- The owner's check at full frame rate, including whether a plain wheel should zoom in the
  full-window layout.
- Not tested: Safari and Firefox, real multi-touch hardware (pinch and double-tap were
  exercised with synthetic events).

Out of scope: rotation; remembering a zoom level across steps; a minimap.

### 2. Hover to trace

- [ ] **Active:** pointing at an object or a link shows what it is connected to.

Why: a reader's first question about a picture is "what talks to what?". Tracing by eye
across a busy scene is slow; the stage can answer it directly.

Scope:

- Pointing at an object keeps it, its links and its neighbours at full strength and dims
  the rest of the scene.
- Pointing at a link keeps the link, its label, its two ends and the dots on it at full
  strength and dims the rest.
- The same by keyboard focus, and by a tap on touch screens.

Data format: no change.

Acceptance:

- [x] Hovering an object highlights it with its links and neighbours and dims everything else, in the current step's scene only.
- [x] Hovering a link highlights the link, its label, its ends and its dots.
- [x] Objects can be reached with the keyboard and show the same trace when focused; Escape clears it.
- [x] A tap traces on touch screens and a tap elsewhere clears it, without breaking double-tap zoom.
- [x] The trace clears on a step change and never disturbs a running transition.
- [x] Works together with camera zoom and pan.
- [x] Reduced motion: no fade.
- [x] `structure.md`, `visual-craft.md` and both READMEs describe it.

Built in engine 0.3.0. Remaining before this is marked shipped:

- The owner's check at full frame rate.
- Not tested: a real screen reader on the focusable objects, and real touch hardware.

Out of scope: showing text about the object (initiative 3); tracing from a metric counter.

### 3. Click an object to inspect it

- [ ] **Proposed:** clicking an object opens a small card saying what it is and its state in this step.

Why: the reference sites attach a short explanation to each part. Today a reader can only
learn about an object from the step text.

Scope:

- A card anchored to the clicked object: its name, an optional one- or two-line description,
  and its state in the current step (how busy, tags, failed or not, what it connects to).
- One card at a time; Escape or a click elsewhere closes it; it closes on a step change.
- Keyboard: Enter on a focused object opens the card.

Data format: one optional field per node for the description. The state part is automatic.

Acceptance:

- [ ] Click and Enter open the card; Escape, a click elsewhere and a step change close it.
- [ ] The card shows name, description when given, and the step's state for that object.
- [ ] The card never covers the object it describes and stays inside the stage.
- [ ] The automatic checks note a description over its word budget.
- [ ] `walkthrough-schema.md`, `wording.md`, `checklist.md` and the reviewer's rubric cover the new field.
- [ ] The sheet shows which objects have a description.

Open questions: whether the card may also carry a link to another walkthrough in the collection.

### 4. Click the object to try a value

- [ ] **Proposed:** on a try step, the reader changes the value by clicking the object it belongs to.

Why: a try step is buttons beside the stage. The reference sites let the reader click the
highlighted part itself, which ties the choice to the thing being changed.

Scope:

- A try step may name the object its variable belongs to. The stage marks that object as
  the one to click.
- Clicking it steps through the options; the buttons beside the stage stay and stay in sync.
- The verdict is shown beside the stage as now.

Data format: one optional field on a try step naming the object.

Acceptance:

- [ ] The named object is visibly marked as clickable on a try step, and only then.
- [ ] Clicking it cycles the options in order and Reset returns to the base.
- [ ] Buttons, number keys and the object stay in sync.
- [ ] It does not conflict with inspect (initiative 3) or with double-click zoom (initiative 1).
- [ ] The automatic checks warn when the named object is not shown in that step.
- [ ] `walkthrough-schema.md`, `techniques.md`, `checklist.md` and the reviewer's rubric cover it.

Depends on: initiatives 1 and 3.

### The collection plan (initiatives 5–10)

Direction set by the owner on 2026-11-20: Diorama grows by **collecting** four kinds of
thing an agent can choose from: templates, components, interactivities and colour schemes.
It must not stay a fixed ten-step explainer: the way something is presented varies with the
subject, and a template is chosen for each piece of work.

Words used below:

- **Format:** how an explanation is presented and moved through. A step story is one
  format. Others have no steps at all: a thing the reader operates, a recorded exchange
  played back, a place where many things work at once.
- **Stage:** how the picture is drawn. The isometric diagram is one stage; a 3D scene is another.
- **Template:** a format on a stage, with its components and its interactions. Today there
  is one: the step story on the isometric stage.

Rules that hold for each of these initiatives:

- **Choose per walkthrough.** Use the template the user names. If they ask for options,
  recommend one and explain the alternatives. Otherwise the agent chooses a suitable
  template and briefly explains why; it need not ask just because several fit.
- **Diorama itself requires nothing.** The core maker, the isometric stage, every
  interactivity and every colour scheme keep working with no dependency, no network and no
  build step.
- **Some templates may require three.js.** A template that needs it says so, ships the
  library with itself so its pages still open offline, and is optional: a piece that does
  not use that template never loads it.
- **One spine for every template.** Whatever the format, a piece answers one question,
  follows one concrete case, lists where its numbers come from, shows state on the picture,
  says what is simplified, opens offline, works by keyboard, has a link to each of its
  states, and can be reviewed on a sheet with automatic checks. Steps, step counts and word
  budgets per step belong to the step story, not to Diorama.
- **A collection has a default template** and colour scheme, so the reader learns the page
  once. One of its pieces may use another template when its subject needs it, and says so.
- Things collected but not yet agreed are not initiatives. They are listed under
  [Collected for later](#collected-for-later) with where they came from.

### 5. Separate the shell from the template

- [ ] **Active:** the page shell talks to a template through a small fixed contract, so another format or another stage can be plugged in.

Built as engine 0.4.0 on 2026-11-20 and in the working tree, not yet committed. It counts
as shipped once the owner has seen it and it is committed. The contracts are written in
`skills/diorama-maker/references/templates.md`.

Why: the step story and the isometric stage are woven into one engine. Until they are
separate, nothing else can share the question, the sources, the sheet and the checks.

Scope:

- A format contract: which states a piece has, how the reader moves between them (steps,
  free exploration, a timeline), which of them the sheet shows, and what each one links to.
- A stage contract: draw a state, give a still for the sheet, describe the scene in text,
  report layout problems, and tear down.
- The step story on the isometric stage becomes the first template behind those contracts,
  with no change in behaviour.
- A piece names its template; with none named it is a step story on the isometric stage.
- The maker's rules are split into those every template keeps (the spine above) and those
  that belong to the step story.

Data format: one optional field naming the template. Existing walkthroughs are unchanged.

Acceptance:

- [x] Both shipped examples render identically before and after, in the single page, the collection and the sheet. Checked on all 34 pages: identical markup at desktop width in light mode and at phone width in dark mode, and identical screenshots on seven pages.
- [x] A second, trivial template used only for testing, with no steps, plugs in without changing the shell. It is `tools/test-template/` (`plain`), checked as a single page and inside a copy of the collection.
- [x] The single-page file still contains only what its piece's template needs. A page built for the test template holds no stage code.
- [x] `SKILL.md`, `walkthrough-schema.md`, `structure.md`, `checklist.md` and `visual-craft.md` separate the spine from the step story and describe the contracts.

Known after-effects, none in the step story itself: on a collection's home page the
Continue link for a walkthrough not yet opened under 0.4.0 has no step number; an address
with an unrecognised last part opens where the reader left off instead of the home page;
the single page grew from 268 KB to 296 KB.

Left for the trace template to settle: the "trace" family described in `structure.md`,
`walkthrough-schema.md` and `visual-craft.md` shares its name with the planned template.
Not checked: other browsers, touch gestures, switching reduced motion while a page is open.

### 6. Component registry and catalog page

- [ ] **Proposed:** every component is registered in one place and shown on one catalog page.

Why: components are hard-coded today. Collecting them needs one way to add a component and
one place where a person or an agent can see what exists.

Scope:

- A registry per template: a component is a drawing function, a one-line description, the
  state it understands and its layout rules.
- **Named connection points.** A component may declare the points where something attaches
  to it, each with the direction a link leaves in, so a link is drawn to a named point and
  finds its own route instead of being placed by hand.
- **Real sizes.** Where a subject has real dimensions, components are drawn to them in one
  unit per template, so objects made at different times fit together.
- **Make it once, add it.** When a piece of work needs a component the registry lacks, the
  agent makes it as a registered component, not as a one-off drawing inside that piece, so
  the collection of components grows with use.
- A catalog page that shows every template, component, interactivity and colour scheme
  live, and an index of the same content that an agent can read to choose. Both are
  generated from the registrations.

Data format: no change; the node types and icons that exist become registered components.

Acceptance:

- [ ] Adding a component touches one registration and nothing else in the engine.
- [ ] A link drawn between two named connection points routes itself and still passes the overlap checks.
- [ ] The maker skill says when to add a component and how, and a component added that way appears in the catalog without a manual edit.
- [ ] The catalog page lists everything registered, opens from disk, and shows each item in light and dark.
- [ ] The maker skill tells the agent to choose components from the index, and the automatic checks warn on an unknown component.
- [ ] The catalog is regenerated or checked by the maintainer tool, so it cannot go stale.

Depends on: initiative 5.

### 7. Colour schemes

- [ ] **Active:** a walkthrough or a collection can choose a named colour scheme. The mechanism, the check and one scheme, `clay`, are built as engine 0.8.1 on the owner's request of 2026-12-11; a second scheme and the catalog page are not.

Why: there was one scheme, in light and dark. Since 0.5.0 the reader can switch between
light and dark, but not between schemes. Different subjects and audiences suit different
looks, and a collection may need to match a brand. The owner's model (2026-12-11):
templates and colour schemes are pre-defined sets of layouts, components and colours, and
an agent is free to mix any of them.

Scope:

- Named schemes as sets of the colour variables the engine already uses, each with its
  light and dark values, for every stage and template at once: a scheme is independent of
  the template.
- A field to choose one; the current look stays the default.
- A contrast check so a scheme cannot make labels unreadable.

As built (0.8.1):

- `"scheme"` in a walkthrough and in `collection.js` (the walkthrough's wins; none means
  `paper`). The shell sets `<html data-scheme>` while the piece is shown and removes it for
  `paper`; the home view and messages use the collection's.
- `engine/schemes.css`: one block pair per scheme and a header listing the 156 variables a
  scheme must set, and the optional ones. `index.html` links it, the shell loads it for a
  collection whose `index.html` does not, and every single page carries a copy.
- `paper` is the engine's own values, unchanged. To let a scheme reach them, a few colours
  became variables with the same `paper` values: an accent with three text strengths (the
  primary button, the current item and step), the strength of a zone title on the isometric
  floor, the outline colour of the flat board, and the colours of the tables page's code card.
- `clay`, after the palette of the tables reference: stone and near-black ink, one coral
  accent, teal in the blue role, amber, a dark code card in both themes; in dark mode warm
  charcoal, with dark cards on the flat board and light objects on the isometric stage.
- `tools/check-schemes.py`, run by `build-single.py --check`: every scheme has both blocks,
  sets every required variable, sets an optional one in both or neither, matches the
  `SCHEMES` list in `diorama.js`, and keeps 130 text-on-surface pairs (shell, both stages,
  both templates) at 4.5:1 or more in both themes.
- An unknown `scheme` is a warning in Checks (both templates) or in the console
  (`collection.js`), and `paper` is used.
- `references/catalogue.md` lists templates, stage components and schemes; the maker, the
  planner's outline reference and the reviewer's rubric treat template and scheme as
  separate choices.

Data format: one optional field, `scheme`, in a walkthrough and in `collection.js`. No
existing file needs an edit and an older `index.html` still works, so under the version
rule of 2026-12-11 this is a patch version.

Acceptance:

- [ ] At least two schemes besides the default, each shown on the catalog page in light and dark. (One scheme, `clay`; there is no catalog page: initiative 6.)
- [x] Node colours and tag tones keep their meanings in every scheme. (`clay` keeps the six roles and the seven tones; its blue is a teal. Checked by eye on four walkthroughs; the check does not measure whether two colours can be told apart.)
- [x] The automatic checks warn on an unknown scheme and on text below the contrast limit. (The first in the page's Checks; the second in the maintainer check, since a scheme's colours are the engine's, not the walkthrough's.)
- [x] The sheet renders in the chosen scheme.
- [x] With no `scheme` anywhere every page is unchanged: the 31 story stills and the 7 tables stills with their whole sheet markup are byte-identical to the state before this work, and the computed colours of every element (color, background, border, outline, fill, stroke, shadow) on five pages in both themes are identical.
- [x] Every combination works: `story` and `tables`, each in `paper` and in `clay`, light and dark, with no console message; in `clay` every text element of both pages, the home view and a sheet measures 4.5:1 or more.
- [x] Moving between a `paper` and a `clay` walkthrough, the home view, a sheet and a message more than twenty times shows no frame with the wrong scheme, leaves the right attribute each time and the same listeners, frame rate and observer.
- [x] `python3 tools/build-single.py --check` passes, and fails for a scheme with a variable removed, with a text colour under 4.5:1, or missing from `diorama.js` (each tried, then reverted).
- [x] `walkthrough-schema.md`, `tables-schema.md`, `collection.md`, `visual-craft.md`, `templates.md`, `catalogue.md`, `checklist.md`, `structure.md`, the starter `AGENTS.md`, the maker's `SKILL.md` and README, the planner's `SKILL.md` and `outline.md`, the reviewer's rubric, `TEMPLATE-REFERENCES.md` and both READMEs describe the behaviour.
- [ ] The owner has looked at `clay` in both themes on both templates and judged it against the reference.
- [ ] A walkthrough written by an agent from the updated references chooses a template and a scheme and says why.

Not verified: Safari and Firefox; a printed page; colour-vision deficiencies (in `clay`
the teal "blue" and the green are closer than `paper`'s blue and green; every table and
chip also carries a name or a number); a collection-level `clay` beyond a scratch copy of
the starter; the moment before a late-loaded `schemes.css` arrives with an old `index.html`.

Known limits:

- `paper` has ten text pairs under 4.5:1 (secondary text on the page and cards, 3.5–4.1; a
  zone title, 4.2; the number of the current outline item, 3.5 light and 2.3 dark; three
  second lines on dark-mode objects, 4.0–4.2). The check pins them at those values and
  keeps them, because changing `paper` changes every existing page. Whether to fix them is
  the owner's decision.
- The white sheen and bevel on isometric objects, the black shade of a pane's soft shadow,
  the three window dots on a laptop screen and the green flash of a changed number are
  literals; they suit light objects and are not part of a scheme.
- A scheme cannot change a layout, a line weight, a radius or a font.
- The reference draws a table's hard shadow in the table's colour and writes white on its
  coral button. `clay` keeps the engine's one shadow colour and writes ink on coral, which
  is what 4.5:1 allows.

Open question: whether a collection may also set a single accent colour of its own. The
accent is now one variable with three text strengths, so this would be a small step; it
needs a contrast rule for a colour the check has not seen.

### 8. A 3D scene stage

- [ ] **Proposed:** a second template that draws the scene in 3D, for subjects where objects and their movement in space carry the explanation.

Why: some subjects are places and machines, not boxes and messages. The reference sites
and the simulator work the owner collected both use toy-scale 3D scenes for these.

Scope:

- A stage behind the contract from initiative 5, built on three.js: one fixed camera angle
  that pans and zooms, models written as code, selection shown on the object.
- three.js ships with the template. Nothing is fetched from the network.
- The same steps, try steps, sources, sheet and checks as the isometric template.

Data format: the template's own scene description, inside the same walkthrough file shape.

Acceptance:

- [ ] A walkthrough using this template opens from disk with no network request.
- [ ] A walkthrough using the isometric template loads no three.js code.
- [ ] The sheet shows a still per step, and the automatic checks report at least overlapping labels.
- [ ] The licence of the bundled library is included with the template.
- [ ] The maker skill says when to choose this template and what it costs in file size.

Open questions: whether the library is one shared file per collection or inlined into each
single page; which kinds of model the first version includes.

Constraint to weigh in the first question: a page over about 1 MB reportedly gets no link
preview on X or Slack (reported in the SIMULAB article; not tested here). The step story's
single page is well under that; three.js inlined would add roughly 700 KB on its own. So
an inlined 3D page will probably lose its preview, and a shared library file keeps pages
small but means a 3D piece cannot be sent as one file.

Depends on: initiative 5.

### 9. Choosing a template: named, suggested or decided

- [ ] **Proposed:** the skills choose a template for each piece in one of three ways, and say which.

Why: with more than one template, the choice shapes everything after it. The owner wants
all three ways to work: naming one, being offered a choice, or leaving it to the agent.

Scope:

- The user names a template: the agent uses it, and says so plainly if the subject fits it badly.
- The user asks for options: offer suitable templates and recommend one based on what the reader needs to do.
- No template or options requested: choose from the available templates for this walkthrough
  and briefly explain why. The collection's default is a starting point, not a restriction.
- A selection guide in the maker: which kind of subject suits which format.
- The planner does the same for a collection's default and for any piece that departs from it.

Data format: none beyond the template field from initiative 5.

Acceptance:

- [ ] The maker's workflow has a "choose the template" step covering the three ways.
- [ ] The selection guide lists every template in the catalog, and the maintainer check fails if one is missing.
- [ ] The planner's outline shows the template of each piece, and the reviewer's rubric asks whether the template fits the subject.
- [ ] Tried with an agent on three requests: one naming a template, one asking for options, and one leaving the choice to the agent even though several fit.

Depends on: initiative 5, and on a second template existing. One does since engine 0.8.1
(initiative 13, `tables`). The maker's `SKILL.md` says in a few lines which of the two suits
which subject, `catalogue.md` lists every template, stage component and scheme, the
planner's outline reference asks for a template and a scheme per item, and the reviewer's
rubric asks whether both serve the reader. That is guidance, not this initiative's
workflow: no maintainer check ties the catalogue to the engine, and nothing was tried with
an agent, so the boxes above stay open.

### 10. The trace template

- [ ] **Proposed:** a second format, in which the reader plays back a recorded exchange and opens each message.

Why: this is what keeps Diorama from being a fixed ten-step explainer. Chosen by the owner
on 2026-11-20 from the candidates below, as the second format after the step story.

What a trace is: the answer to "what was actually said, in what order, and what was inside
it?" A login, a payment, an API call across services, a door controller talking to its
server, a network handshake. The step story explains why something happens; the trace
shows the exchange itself.

Scope of the first version:

- **The exchange as data:** the objects that take part, and an ordered list of messages.
  Each message has a sender, a receiver, the path it takes, a kind, a short label, a time
  and a size, and a list of fields: name, value, and one line saying what the field is for.
- **Phases:** the messages grouped into four to six named phases, each with a few words of
  caption, two or three sentences of detail and three facts.
- **Three linked views of one position in the exchange:** the stage, where the current
  message travels between objects; the message list, which fills in as the exchange plays;
  and the detail of the opened message, field by field.
- **Moving through it without steps:** play and pause, one message forward or back, speed,
  jump to a phase, click a row to open that message. Every message has its own link.
- **Playback holds long enough to read.** At normal speed each message stays for 1 s for a
  short label, plus 0.25 s for each word beyond three, counting the label and the caption
  shown with it. Speed settings scale that; nothing is ever shorter than the travel itself.
- **Shown, not stated:** a lost message stops and is marked; a protected one carries a lock;
  a slow one is visibly slow against the others.
- **The spine:** the question, the sources list with data and assumption, a note of what
  was left out of the exchange, the sheet (one still per message, with its fields) and
  automatic checks.
- It draws on the isometric stage and uses its components, the camera and hover tracing.
  It needs no dependency.

Data format: a new shape for this template, in the same kind of file as a walkthrough.

Version: a patch version unless building it breaks existing data or an existing template
or stage, which would make it a minor version.

Automatic checks, at least: every sender, receiver and path exists; times never go
backwards; every message has a label; a field note over its word budget; a phase with no
messages; a number in a field that is not in the sources list.

Out of scope for the first version: a byte-level view with a hex dump; a separate sequence
diagram view; editing or recording a trace in the page; importing a capture file.

Acceptance:

- [x] The chosen format is named here and its scope written before work starts.
- [ ] An example trace ships with the maker and plays through from disk, in the single page and in a collection.
- [ ] From one collection outline, read Story → Trace → Story without leaving the collection.
  Open each walkthrough by direct link and open its review sheet.
- [ ] Play, pause, step forward and back, speed, jump to a phase and open a message all work by pointer and by keyboard.
- [ ] The stage, the message list and the detail always show the same position, including after a link straight to a message.
- [ ] Lost, protected and slow messages are each visibly different on the stage and in the list.
- [ ] The sheet shows every message with its fields, and the automatic checks above report planted defects.
- [ ] Its data format, word budgets, checklist and review rules are written the way the step story's are.
- [ ] The step story is unchanged.
- [ ] The owner has read a trace made for a real subject.

Open question: whether a field may be marked as an example value that differs per run.

Candidates not chosen now are listed under [Collected for later](#collected-for-later).

Depends on: initiative 5.

### 11. Explanation beside the picture

- [ ] **Active:** the explanation sits inside the stage card next to the picture, and a step may put one short note on the stage beside an object. Built as engine 0.6.0; waits for the owner's check.
- [ ] **Active:** Back and Next stay in one place from step to step, and a collection or a walkthrough may put the explanation beside the stage card instead, as three cards (`"explain": "side"`). Built as engine 0.7.0 after the owner compared another lesson site whose side cards keep their size (2026-11-26); waits for the owner's check.

Why: readers of a published collection said they had to look back and forth between the
picture in the middle and the explanation at the far right edge, and that the explanation
did not sink in. A layout experiment on that collection (2026-11-25) compared four places
for the explanation; readers liked the note beside the object, and the owner chose the pane
inside the stage card. The owner asked that the note be a component a scene may add, not a
layout mode.

Scope:

- The explanation is a pane floating over the right of the stage, inside the stage card; the
  picture is framed in the room beside it. On a narrow page it follows the picture in the
  same card. Goals and sources are collapsed lists at the end of the pane.
- Back and Next stay in reach: at the pane's bottom edge when the pane scrolls, at the bottom
  of the screen on a narrow page. A try step's options, and then the verdict, are brought
  into view in a pane that scrolls.
- `scene.bubble`, `{ at, text }`: one short note beside one object. The stage places it; it
  has no pointer, comes in after its object lands, and does not move.
- (0.7.0) Beside the picture, the step's text sits in a slot as tall as the walkthrough's
  longest step (every step's text is laid out, invisible, in the same place), so the pane keeps
  its size and Back and Next do not move. A try's options and verdict are left out of the slot.
- (0.7.0) `explain`, in `collection.js` or a walkthrough: `"inside"` (default) or `"side"`, a
  column of three cards beside the stage card: the step, the running numbers as rows, the goals
  and sources. A running number the step changed stays tinted until the next step. The step
  card is sized as if the goals card were closed, so opening the goals or the sources never
  shrinks it (asked for by the owner on 2026-11-26); the open list scrolls inside its card.

Data format: one optional scene key, `bubble` (0.6.0); one optional field, `explain`, and one
label, `numbers` (0.7.0). No existing file needs an edit.

Acceptance:

- [x] Both shipped examples open, step through and show no warnings on their sheets, with no bubble.
- [x] At 1440 × 900 and on a wide monitor the pane covers no object, label or bubble; Back and Next are always visible.
- [x] On a try step the options are visible when the step opens and the verdict after a choice, at 1440 × 900 and at phone width.
- [x] A bubble is drawn on the stage, on its sheet tile and in the text alternative; it appears after its object lands and holds one place.
- [x] A bubble prefers the room its scene already takes, so the framing changes little (checked on a ten-step walkthrough with a bubble on every step: the same framing on 2 steps, within 4% on 5 and up to 10% wider on 3).
- [x] A malformed bubble (unknown object, a zone, an object not shown, empty text, not an object) is reported in Checks and nothing fails to draw.
- [x] The automatic checks note a bubble over 20 words and report a bubble that covers something (rule 8).
- [x] `walkthrough-schema.md`, `wording.md`, `techniques.md`, `checklist.md`, `structure.md`, `templates.md`, `collection.md`, the reviewer's rubric and both READMEs describe the behaviour.
- [x] (0.7.0) Back and Next sit at the same height on all ten steps of both shipped examples and of a ten-step walkthrough with bubbles, in both layouts, at 1440 × 900 and 1440 × 1280; the one exception is a try step, 3 px lower at 1440 × 1280, whose options are not counted in the slot. In 0.6.0 they moved by up to 104 px.
- [x] (0.7.0) With `"side"`, the column fills the height beside the stage at 1440 × 900 without the page scrolling, and follows the stage card at 1000 px and at phone width; a walkthrough's `explain` overrides the collection's, and an unknown value is reported in Checks.
- [x] (0.7.0) The owner has checked both layouts (2026-11-26).
- [ ] The owner has read a walkthrough in the new layout and checked the bubble's timing at full frame rate.
- [ ] A walkthrough written by an agent from the updated references uses bubbles sensibly.

Not verified: a window between 601 and 1099 px wide was looked at once only; right-to-left
text; a bubble on a scene with a summary card in the same corner beyond the one case tried.

Relation to initiative 3 (click an object to inspect it): the bubble is the author's note
for a step, always shown and one per scene. The inspect card is the reader's question about
any object, shown on demand. They can share the placement code; neither replaces the other.

Out of scope: several bubbles in one scene; a pointer from the bubble to its object; a
bubble on a link or a zone; a reader control to hide bubbles; dragging the pane.

### 12. Motion and components on the stage

- [ ] **Active:** a walkthrough can show what each object is doing, and draw people, buildings and packets as illustrations. Built as engine 0.8.0; waits for the owner's check.

Why: next to the reference site ([Well-Kept Secrets](https://well-kept-secrets.vercel.app/),
see [Template references](TEMPLATE-REFERENCES.md)) the stage could only say "busy", "in
trouble" or "failed" about an object, every person was the same pawn, and everything that
travelled was a dot. A security or networking story needs to show who is listening, what is
sealed and what is under attack without a sentence for each.

Scope:

- Node state `motion`: `radio`, `ring`, `alarm`, `glow`, `spin`, `float`, `blink`; one loop
  per object, stopped by Pause. Node state `hit: true`: one shake when the scene arrives and
  on Replay.
- Link styles `infected` (red marching dashes) and `tunnel` (a sleeve; packets inside are muted).
- An actor's `look`: `person` (as before), `figure`, `attacker`, `robot`. A new node type
  `building` with `form`: `bank`, `office` (default), `house`.
- Flow kinds drawn as objects: `sealed`, `key`, `file`, `poison`. A flow's `label`, a pill
  that travels with each packet. A link's `badge`, a glyph on its middle, also per step.
- Three glyphs for these scenes: `wifi`, `bank`, `building`.
- Around the stage: a legend entry eases in when its kind starts moving, the chapter tag
  slides in after its block, a goal reached on the step pops its checkmark and the count
  eases in, a chip's tint eases, and the outline item a search result led to flashes once.
- An example that uses every field: `walkthroughs/coffee-shop-wifi.js` in the starter
  collection, status `drafted`.

Data format: the optional fields above and consistency rule 11 (an unknown value of one of
them is reported and drawn as the default). No existing file needs an edit; a walkthrough
that uses none of the fields is drawn as before.

Acceptance:

- [x] Both shipped examples are unchanged: all 23 sheet stills and their text alternatives are byte-for-byte those of 0.7.0, and at steps 2, 4, 5, 7 and 10 of each the live stage's framing, objects, pills, explanation and the positions of every region are identical (the only difference in markup is one empty group per link).
- [x] Each motion loops on the step that asks for it, stops under Pause and does not run with reduced motion, where its resting drawing is shown instead (checked by listing the running animations on six steps of the example).
- [x] `hit` shakes the object when the step arrives, on Replay (button and `R`) and when a try option with it is chosen, each time; never with reduced motion.
- [x] The three looks and the three building forms draw in the light and the dark theme, take every state (dim, failed, glow) and carry the usual name pill.
- [x] The four object kinds show on the stage, in the legend, as one packet at rest with reduced motion and on the sheet's stills, in both themes.
- [x] A flow's label travels with each packet on the way out and fades at both ends of a link; a label over 14 characters raises a note.
- [x] A badge set on a link or in a step is drawn on the middle of the link, is laid out around, and is reported when it covers an object (rule 8).
- [x] `infected` and `tunnel` draw as described; a packet inside a tunnel is muted.
- [x] An unknown `motion`, `look`, building `form`, flow or legend `kind` and `badge` is reported in Checks (rule 11) and nothing fails to draw.
- [x] The stage's text alternative names the motion, a struck object, an attacker, a bot, a building, a link's style and badge, and the kind and label of what moves.
- [x] The legend entry, the chapter tag, the goal checkmark with its count and the outline flash each play once at the right moment and not with reduced motion.
- [x] Switching between walkthroughs ten times leaves the same number of listeners, the same frame-loop rate and one stage.
- [x] `python3 tools/build-single.py --check` passes, and a single page built from the example opens with no console message.
- [x] `walkthrough-schema.md`, `visual-craft.md`, `templates.md`, `checklist.md`, the planner's `outline.md`, the reviewer's rubric, `TEMPLATE-REFERENCES.md` and both READMEs describe the behaviour.
- [ ] The owner has watched the motions, the shake and the interface motions at full frame rate, and judged the drawings (the figure, the hooded attacker, the bot, the three buildings, the four packets).
- [ ] The example has had an independent review; it was written by the agent that built the fields.
- [ ] A walkthrough written by an agent from the updated references uses the new fields sensibly.

Not verified: Safari and Firefox; a real screen reader; a phone beyond one screenshot at
390 px; right-to-left text.

Known limits:

- A travelling label and the drawing of a motion (arcs, rings, the spinner) have no fixed
  place in the layout, so the overlap check (rule 8) does not cover them, and the camera does
  not make room for them beyond its usual margin.
- An object is redrawn while it changes, which restarts its loop; a loop runs freely only
  once the step has settled.
- Metric chips already eased in a value that appears or disappears and count up a value that
  changes; 0.8.0 adds only the eased tint. The legend lists every kind for the whole
  walkthrough as before; what eases in is the entry whose kind the scene starts moving.
- A label is not shown on the way back of a `bounce`, where the packet is a response.

Out of scope: the reference's challenge, sandbox and case-file modes; reading aloud; a new
template; several motions on one object; a motion on a link other than the two styles; a
picture or a photograph as an object.

### 13. The tables template

- [ ] **Active:** a second template, `tables`, tells a step story on a flat board of tables, code and an app screen. Built on the owner's request of 2026-12-10 as engine 0.8.1, together with initiative 7. Waits for the owner's check.

Why: the isometric stage draws machines and the messages between them. A subject where the
thing that moves is rows (a query and its result, a join, a write that changes what a
screen shows) had to be told with cylinders and dots, and the rows themselves could not be
shown. The reference is [Well-Structured Queries](https://well-structured-queries.vercel.app)
(see [Template references](TEMPLATE-REFERENCES.md)).

Scope, as built:

- A stage, `flat` (`engine/stage-flat.js`, `.css`): a pannable, zoomable flat board on a
  grid, with zones, table cards (glyph, name, count badge, columns, rows, key chips whose
  colour follows the key's value, a dashed NULL chip, one colour per table), one or more app
  windows (address bar, heading, filter chips, item cards, footer; empty, loading and
  filled), dashed notes, links of three kinds between rows, cards and nodes with an optional
  travelling dot, and bubbles pinned above a node in three tones. Four row states: picked,
  dim, new, gone. One camera for the whole walkthrough. Text alternative and stills.
- A template, `tables` (`engine/template-tables.js`, `.css`): the story's header,
  explanation (two paragraphs, callout, what changed, Back and Next in one place, goals,
  sources), `explain` as `"inside"` or `"side"`, a one-line step strip, a code card (numbered
  lines, a band that slides to the lines the step is about, an optional strip of phases) and
  a result card that mirrors one table. Sheet, automatic checks (rules 1–7 of
  `tables-schema.md`, sources, word budgets), search, positions and keys as in the story.
- The starter page `assets/walkthrough-tables.html` with `assets/example-tables.json`, and
  one example in the starter collection, `walkthroughs/who-may-open.js`, status `drafted`.
  `tools/build-single.py` builds and checks a starter page for every template that has an
  example.

Data format: `references/tables-schema.md`. No existing file needs an edit; no contract in
`templates.md` changed (the `flat` stage's own additions are listed there), so this is a
patch version. The template's colours are variables listed in
`engine/schemes.css` (one more, `--fl-edge`, for outlines; seventeen for the code card), so
it is drawn in every colour scheme.

Acceptance:

- [x] `python3 tools/build-single.py --check` passes, and the single page built with `--template tables` opens from disk with no console output and no request.
- [x] In the starter collection opened from `file://`: the outline lists the example; it opens by a direct link, by a link to step 3 and at `#/who-may-open/sheet`; search finds "key finds" in it; going story → tables → story → tables without a reload works; no console message; its Checks block shows 0 warnings and 0 notes.
- [x] The three story examples are unchanged: all 31 sheet stills, the whole sheet markup and every step's text alternative and explanation are byte-for-byte those of 0.8.0 (compared against a copy of the folder taken before the work).
- [x] The example shows every board element at least once: zones, tables with key chips and NULL cells, the app empty, loading and filled, a note, `key`, `feed` and `scan` links, travelling dots, bubbles in all three tones, the four row states, highlighted code lines with phases, a step with its own code text, and the result card.
- [x] Pause stops the travelling dots, the marching dashes and an entrance half way; Replay plays the step's arrival again; with reduced motion the board is drawn settled, with no entrance, dot or running animation.
- [x] Text on the new surfaces has a contrast of at least 4.5 to 1 in the light and the dark theme (73 colour pairs computed from the theme's variables, lowest 5.08, and every text element of the board and the panes measured on step 5).
- [x] At 1440 × 900, 1024 × 768 and 390 × 844 no region overlaps another, the controls cover no node, and the page does not scroll sideways, with `"inside"` and with `"side"`, and for a walkthrough with no code and no result.
- [x] Switching between walkthroughs ten times leaves the same number of listeners, the same frame-loop rate and one resize observer; the home view and the sheet run no frame loop.
- [x] A walkthrough with broken references, an unknown state, kind or tone, a wrong count in a bubble, overlapping tables, a line number past the end of the code and an unknown `result` reports each in Checks and still draws.
- [x] `tables-schema.md`, `walkthrough-schema.md`, `visual-craft.md`, `templates.md`, `checklist.md`, `structure.md`, `collection.md`, the starter `AGENTS.md`, the maker's `SKILL.md` and README, the reviewer's rubric, `TEMPLATE-REFERENCES.md` and both READMEs describe the behaviour.
- [ ] The owner has read the example and judged the drawings (table cards, rows, chips, the app window, links, bubbles) and the page's layout: the code and the result under the board, the explanation beside it, the one-line strip.
- [ ] The owner has watched the motion at full frame rate: rows arriving, links drawing, dots, the code band, the count badges.
- [ ] The example has had an independent review; it was written by the agent that built the template.
- [ ] A walkthrough written by an agent from `tables-schema.md` alone uses the format sensibly.

Not verified: Safari and Firefox (a link that comes in is uncovered through an SVG mask
whose stroke is animated; only Chromium was tried); a real screen reader; touch on a real
phone (pinch, double-tap); widths between 601 and 1099 px other than 1024; right-to-left
text; text wider than a Latin letter in table cells beyond what the width measurement gives;
a board much larger than the example's.

Known limits:

- At a page about 1,100 px wide and 900 px tall (a 1440 × 900 window with the map open) the
  board is drawn at about 0.72×, so 12 px row text shows at under 9 px, and the code card
  shows three or four lines before it scrolls. The reader can zoom; a larger window shows more.
- A link is one curve between two anchors chosen by where its ends lie; it is not routed
  around other cards, and the overlap check does not look at links or at travelling dots.
- The count badge is counted by the board, not written by the author, so there is nothing
  to check it against; the check covers counts stated in bubbles.
- The automatic check of "every number is in `sources`" is the story's: a note when a
  walkthrough has neither `sources` nor `note`. Matching each number to an entry is the
  reviewer's work.
- A step's scene is complete in itself; nothing carries over, so scenes repeat their `show`
  and `state` lists.

Relation to other initiatives: this is a second **template** on a second **stage**, and it
gives initiative 9 (choosing a template) the second template it depends on; the maker now
carries a short "which template" note, and initiative 9 itself stays Proposed. It is not
the second **format** of initiative 10: a tables walkthrough is still a step story, and the
trace, where the reader plays back a recorded exchange, is still to build. The trace can
reuse the code card (lines with a sliding band) for a message's fields. Initiative 5's
contracts carried the template without a change to the shell, the story or the isometric stage.

Out of scope: the reference's practice, cheatsheet, challenge and progress modes; tree and
B-tree drawings; charts in the app window; try steps; hovering a row to trace its links;
free input of a query.

## Collected for later

Found while collecting, not agreed, not scheduled. An item moves up into an initiative when
the owner decides to build it.

### Mixing across stages

- **Components of one stage on the other:** a table card beside an isometric server, or an
  isometric object on the flat board. Not possible today: each stage owns its scene format,
  its projection, its camera and its overlap check, and a template is bound to one stage
  (`defineTemplate(name, { stage })`). It would take either a way to mount two stages in
  one picture under one camera, or drawing the flat components inside the isometric stage
  (a table as a flat card standing on the floor), plus one overlap check for both. Raised by
  the owner's "mix any of them" model on 2026-12-11; templates and schemes already mix freely.

### Templates

- **Lab.** One input on a control drives a small model, and every part, reading and verdict
  is computed from that model, so nothing on screen can disagree. The reader sets any
  value, not one of a few presets. Open design point: Diorama's data is plain values, and a
  model needs formulas, so this template must say how a model is written and checked by
  hand. This is the "explorable" candidate with a concrete design. Source: SIMULAB.
- **Three chapters by contrast.** The wrong way, the right way, too much; one idea each
  with a two-line card, ending on one sentence. A short format for one cause and its limit.
  Source: SIMULAB.
- **Self-assembly.** The scene builds itself piece by piece, each piece shown with the line
  or the reason that placed it. For "how is this put together". Source: SIMULAB.
- **Live system.** Many things working at once on one clock; the reader selects what to
  follow, and the selected thing gets an outline, a ground glow and its route drawn ahead.
  Needs the 3D stage. Source: the Nyxera simulator article.
- **Comparison.** Two designs side by side on the same case.
- **Leads, known by title only:** a system run like a strategy game; something spreading
  over a grid (a wildfire); a machine opened up to show its inside; a thing built up layer
  by layer; a book of pages. Source: examples listed in the SIMULAB article.

### Interactivities

- **Hold to act.** The reader holds a key or a button to do something for as long as it is
  held (heat, feed, pull), and the outcome depends on how long. Belongs with the Lab
  template. Source: SIMULAB.
- **Selection in the scene.** Outline, ground glow and the route drawn ahead for the chosen
  object; a stronger signal than dimming alone. Consider for initiatives 2 and 3. Source:
  the Nyxera simulator article.

### Sharing and look

- **A cover image** at 1200×630 made from a chosen state, for link previews.
- **A size limit for a shared page**, about 1 MB, checked by the maintainer tool.
- **Interface text in the reader's language**, from a small dictionary; today it is fixed
  in English.
- **Open fonts shipped with the engine**, with their licences, so the look does not vary by
  machine. Costs file size against the limit above.
- **Measuring a reference look** (sampled colours, panel sizes) as the procedure for making
  a new colour scheme. Source: the Nyxera simulator article. Belongs with initiative 7.

### Engine

- **A contract number.** The shell states which contract it implements and each template
  file states which it needs, so a newer template copied into a collection with an older
  engine says so plainly. The version rule does not cover that case.

### For the 3D stage

- **A shared size contract** in the brief when more than one agent builds models, so their
  parts fit together.
- **Tone mapping that keeps pale colours**, checked by sampling a rendered frame against the
  scheme's values.
- **Position as a function of time**, so any moment can be drawn on its own and the sheet's
  stills are exact.
- **A sweep for objects passing through each other** along their paths, as an automatic check.

Source for all four: the Nyxera simulator article.

## Shipped index

- [x] **Shipped:** 0.2.1, sixteen engine fixes from the 0.2.0 review, no data format change (commit `b059fcc`).
- [x] **Shipped:** 0.2.0, the question, the sources list, try steps, the review sheet and the automatic checks (commit `485e487`).
- [x] **Shipped:** 0.1.0, the three skills, the isometric stage, the single page and the collection shell (commit `0efe450`).

These three shipped before this roadmap existed, so they have no completion record.

## Definition of done

An initiative is done when:

1. Every acceptance box under it is ticked, each checked in a browser or by a stated test.
2. Both shipped examples still open, step through and show no warnings on their sheets.
3. The engine version is raised, `walkthrough.html` is regenerated and
   `python3 tools/build-single.py --check` passes.
4. The reference documents and both READMEs describe the behaviour as it now is.
5. Its detail is moved to `docs/completed/` and its line is in the Shipped index.
6. Anything not verified is written down in the completion record, not left unsaid.
