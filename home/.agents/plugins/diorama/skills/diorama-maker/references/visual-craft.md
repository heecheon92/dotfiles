# Visual and motion craft

What makes a stage look rich, and how to build one. The values are a tested starting point;
choose your own colours and artwork. `assets/walkthrough.html` implements the illustrated
diagram stage described in the first half with these values; the trace and 3D sections are
reference values for stages you build yourself. Read this before building or changing a
stage, and when a sheet shows an overlap or a scene that looks lost.

In the engine, the first half is two layers: the isometric stage (`engine/stage-iso.js`,
`.css`: projection, objects, links, dots, camera, tracing) and the page of the `story`
template around it (`engine/template-story.js`, `.css`: step transitions, numbers and text
around the stage). `templates.md` holds the contract between them. "Flat board stage"
describes the engine's second stage (`engine/stage-flat.js`, `.css`) and the page of the
`tables` template around it (`engine/template-tables.js`, `.css`). "Colour schemes" describes
the named sets of colours either stage can be drawn in. The trace and 3D stages
below are not in the engine. Drawing state on the object is a rule for every template.

## What "rich" is made of

Seven things separate these stages from a plain box-and-arrow diagram. Each can be added
independently, and the first three do most of the work.

1. **Objects are illustrations built from layers**, not shapes with a fill.
2. **Things arrive, change and leave with motion that has weight**: they drop, settle, draw, fade.
3. **Something is always gently moving**: a stream of dots, a pulse on the hot node.
4. **State is drawn on the object**: a gauge, a glow, a tag, a cross.
5. **The camera reframes** so the current content always fills the stage.
6. **Every number and label animates when it changes**, so the eye is led to what is new.
7. **The page chrome shares the stage's style**: paper, ink lines, sticker shadows, one typeface.

## Illustrated diagram stage (story walkthroughs)

Plain inline SVG and one `requestAnimationFrame` loop. No drawing library.

### Projection and floor

- Isometric with a 2:1 tile. A grid unit maps to 14 px across and 7 px down:
  `screen = [14·(x + y), 7·(x − y) − z]`, `z` in pixels. Draw order is by `x − y`.
- The floor is a faint diamond grid pattern (one 28×14 diamond, 0.8 px line at 30% opacity)
  under a radial mask that fades it out towards the edges. The mask is re-centred on the
  camera every frame, so the grid looks endless and never shows an edge.
- Layers, back to front: floor marks → links → moving dots → objects → pills and link labels →
  cards in screen pixels. Dots sit under objects so they slip beneath a block at each end.

### A block is eight layers

Flat rectangle versus illustrated block is this stack, bottom to top:

| Layer | What | Reference values |
|---|---|---|
| 1 | contact shadow: the silhouette, shifted down, blurred | warm brown, 26% opacity, blur σ 6.5 |
| 2 | silhouette filled with the side gradient | vertical, slightly darker at the bottom |
| 3 | right-hand face darkened a touch | dark brown at 5% opacity |
| 4 | top face with its own, lighter gradient | diagonal |
| 5 | sheen: the top face shrunk, raised, blurred, white | 22% opacity, blur σ 2.2 |
| 6 | bevel: a light line along the two front top edges, plus a faint dark twin just below | white 75%, 1.6 px |
| 7 | ink outline, round joins | 1.9 px, near-black warm ink |
| 8 | icon centred on the top face; name on the front face | 24 px icon, 1.9 px stroke; 13 px bold text |

- Every corner is rounded by a small quadratic curve (radius 6–12 px). Sharp corners read
  as technical drawing; rounded ones read as a toy.
- Each colour is two gradient pairs (top, side) in one pastel hue. Six or seven named colours
  cover a collection. Ink is one warm near-black used for every outline and all text.
- Default block: 4 grid units wide, 46 px tall.

Other objects follow the same recipe: a cylinder for stored data whose fill level is a
coloured liquid with a meniscus; a small laptop with a miniature browser drawn on its screen;
a platform with a crowd of two-tone pawns that fills from the centre outwards; a row of discs
for a queue; a dashed floor rectangle with its name painted on the floor for a zone; a dashed
wireframe box for something that is gone.

People and buildings are drawn the same way, in ink over theme colours:

- An `actor` is a plain pawn unless it has a `look`. `figure` is a standing person about 55 px
  tall: shoes, trousers, a top in the node's colour, a face and hair. `attacker` is that person
  under a dark hood with the face in shadow. `robot` is a small bot on wheels with a visor;
  its eyes close for a moment every 4.2 s, with no `motion` asked for. All stand on the pawn's disc.
- A `building` is a low plinth, walls in the node's colour and a pitched roof whose gable
  looks down-right. The two visible walls carry the façade: `bank` has pale columns between a
  lintel and a step, with a door under the gable; `office` (58 px walls) has rows of windows;
  `house` has a door, three windows and a chimney. Its name is a pill, as for a person.
- Use a `figure` for a named person the story follows and keep the pawn for anyone else. Use
  `attacker` only for someone acting against the others, and a building for an organisation
  seen from outside (the bank, the office), not for one of its machines.

### Pills, tags and cards

- A pill is a rounded rectangle (21 px high) with a thin ink stroke and a **solid ink copy
  offset 2 px below it**. That hard offset shadow, used on every pill, button and card, is the
  "sticker" look that ties stage and page together.
- Tones are background/text pairs: paper, green, amber, red, violet, gray.
- A gauge pill holds an icon, a 28×7 px track and a percentage. The fill is green below 60%,
  amber below 85%, red above.
- Pills stack upward from the object's top corner, 26 px apart.

### State on the object

| State | Drawing |
|---|---|
| busy | gauge pill; on a cylinder, the liquid level |
| in trouble | blurred warm glow behind the object, 30% tint over it, pulsing 0.4 ↔ 1 opacity every 1.3 s |
| failed | grey wash at 62%, red cross, icon hidden |
| not involved | pale wash at 45% |
| value or status | a tone pill with two or three words |

### Motion on an object

A node's `motion` is one loop that runs while its step is shown. It says what the object is
doing, which a tag would otherwise have to spell out.

| `motion` | Drawing | Loop | Use it for | Not for |
|---|---|---|---|---|
| `radio` | three arcs leaving each upper side | 1.5 s ease-out, arcs 0.22 s apart | a thing that broadcasts: a wireless router, a beacon | any sender; a dot on a link already shows sending |
| `ring` | three rings spreading on the floor under it | 2.4 s ease-out, 0.8 s apart | reach: everyone nearby gets it | a single receiver |
| `alarm` | a red ring pulsing around its foot | 1.1 s | the one object that is raising, or is the subject of, an alert | general trouble; that is `heat` |
| `glow` | a soft warm halo behind it | 3 s | the object that was just proved, chosen or trusted | marking what is new; the spotlight does that |
| `spin` | the glyph turns inside a dashed ring; with no glyph, a small spinner at its top corner | 0.9 s linear | work in progress that the step waits for | a busy server; that is `load` |
| `float` | the object bobs 3 px over its shadow | 3.2 s | something that hovers or is not anchored: a drone, a rogue device | emphasis |
| `blink` | a small status light on the body (a reader's own light, a bot's antenna) | 1.6 s in two steps | "switched on and passing traffic" | an error; use a tag or `alarm` |

`hit: true` shakes the object once (0.5 s, 3 px sideways, dying away) when the scene has
arrived, and again on Replay. Use it at the moment something strikes: a password read, a fake
page delivered. A scene that keeps `hit` for several steps shakes on each of them, so set it
on the one step where it happens.

- At most two objects move in one step, and usually one. A motion on every object says nothing.
- A motion must be true: what spins is really working in this step, what glows was really verified.
- Every motion has a resting drawing (the arcs, the rings, the halo, the dashed ring, the lit
  light). Stills and reduced motion show that drawing; only `float` and `hit` leave no trace,
  so never let either carry a fact the text does not state.
- Drawings that scale or turn are drawn at the origin of a translated group, so they scale and
  turn about their own centre whatever the camera does.
- The entity is redrawn while it changes, which restarts its loop; it runs freely once the
  step has settled.

### Links

- Lines run along the floor axes, with elbows where needed and 9 px rounded corners. Each end
  is clipped to the object's outline and stops 3–4 px short.
- Styles: solid; dashed (5/4.5); unused (grey, 4/5); broken (red, 7/6, no arrowheads); heartbeat
  (thin green dots); infected (red, 2.6 px, 7/6 dashes marching toward the far end, one
  dash and gap every 0.7 s); tunnel (a 14 px sleeve around a faint dotted line, in the scheme's
  violet).
- A link's badge is a 19 px disc with a 12 px glyph on the middle of the line, with the same
  hard offset shadow as a pill. It has a fixed place, so stacks and labels are laid out around
  it; on an infected or broken link it is tinted red.
- A link label is a small pill. Its position is chosen once per step by trying about nine
  places along the line on either side and scoring each: heavy penalties for covering an
  object, another label or a pill; a small penalty for covering the line itself or for being far
  from the middle. Long labels may wrap to two lines. The search makes collisions rare, not
  impossible: when no free place is left, the page reports it (rule 8) and the fix is in
  the data, below.

### Taste, with numbers

Judge these on the sheet's tiles, which show each step at the framing a reader gets.

- **Room before fit.** Place neighbours 9 grid units apart (7 at the least, never under 6).
  A block is 4 units wide, so 9 leaves about 5 units of floor between two objects, room
  for their tags, pills and link labels. At 7 the objects read as crowded.
- **The reader zooms; do not cram for the first framing.** The camera fits every visible
  object, and the reader can zoom from 0.5× to 4×, pan and double-click an object to centre it.
  Do not pull objects closer only so that the whole scene's labels stay large at the
  default framing.
- **Labels stay readable when zoomed.** The smallest text on the stage is the 9 px line under
  a node's name; link labels are 9.5 px. When the view pulls so far out that the smallest
  text falls under 8 px on screen, the page raises a note. A note caused by 9-unit spacing
  may stand; say so in the handoff. When the scene is far wider than that, use fewer
  far-flung objects or fold a long row, rather than closing the gaps.
- **No lonely object.** One object alone in a wide empty floor looks lost: start step 1
  with two, 9 grid units apart.
- **One highlight per step.** The spotlight already marks what is new or changed. Add at
  most one `heat` glow, on the node the step is about; leave the rest calm or `dim`.
- **Tags are two or three words.** A longer value belongs in the text.

### Fixing an overlap

A rule 8 warning, or a tile where a label covers an object, another label or the thing it
names, is fixed in the data with a coordinate or a text. Try in this order:

1. Shorten the text: a link label to the two words that matter, a tag to its value, a
   summary-card line to its number.
2. Move a node: change its `x` or `y` by 1–3 units, keeping neighbours about 9 apart (never
   under 6). Moving objects apart usually beats moving them closer. A node
   has one position for the whole walkthrough, so look at every tile again afterwards.
3. Change a link's `route` (`x-first` or `y-first`) so its label has free line to sit on.

Never fix it by deleting the label, tag or card line that carries the information. A link
label may be hidden with `"label": ""` only in a step where it says nothing new, as on an
`off` link.

### Moving dots

- A flow spawns dots at a steady rate and moves each at constant speed along the path
  (155 px/s) using the path's own length function. Slow kinds are a fixed fraction of that.
- Kind is shape and colour: round warm dot for a request, larger square for a heavy one, dark
  square for a write, small ringed dot for a ping. A dot coming back turns green.
- Between two links a dot disappears for 0.16 s, as if inside the node.
- Arrival is marked: a green ring that scales 0.8 → 2 and fades in 0.45 s. A failure is a red
  disc with a white cross that bursts to 2.3× in 0.65 s. A dot held at the far end pulses its
  stroke until released.
- Raise the rate to show more traffic. A queue of discs that grows shows a backlog.
- Four kinds are drawn as objects about 15 px wide instead of dots: an envelope with a small
  green padlock (`sealed`), a gold key (`key`), a page with a folded corner and a seal
  (`file`), a red diamond with a white mark (`poison`). Use them when the reader must tell
  what is travelling, not only that something is.
- A flow's `label` is a 15 px pill that rides 3 px above each packet on its way out. It fades
  over the first and last 30 px of a link, where it would slip under an object. Keep it to
  one or two words; a link's own label names the link, the travelling label names the cargo.
- Inside a tunnel a packet is drawn at half strength: the reader sees that something passes
  and that it cannot be read.

### Step transitions

The scene for the next step is diffed against the current one by object id.

| Phase | What happens | Duration | Easing |
|---|---|---|---|
| exit | removed objects fade and sink | 420 ms | cubic in-out |
| change | persisting objects tween every numeric property (gauge, glow, count, size) | 820 ms | cubic in-out |
| enter | new objects **drop in from 120 px above**, back to front, 130 ms apart; the shadow tightens as they land | 680 ms | cubic out with a back overshoot on the drop |
| links | a new link draws itself from its start once both ends have landed; arrowhead and label appear at the end | 560 ms | cubic in-out |
| settle | flows restart; a one-shot spotlight pulses on the floor under each new or changed object; an object with `hit` shakes once | 1.5 s (shake 0.5 s) | ease-out |

- Phases overlap: changes start about halfway through the exits, enters start three-quarters
  through the changes.
- Text on a tag cross-fades in the middle of the change (out by 42%, in from 55%).
- "Replay" jumps to the previous step and animates forward again; on a try step with an
  option chosen it replays the move from the base to that option.
- Choosing an option on a try step runs the same exit, change and enter phases between the
  base and the option. The explanation text does not slide.

### Camera

- The SVG `viewBox` is the camera. It is fitted to the bounds of everything visible with a
  margin, capped at a maximum zoom, and eased to the new framing over 820 ms.
- All framings are planned when the walkthrough loads. If the next step's content still fits the
  current framing with a small margin, the framing is kept. This avoids a wobble on every step.
- A try step has one framing that fits its base and all its options, so choosing never
  moves the camera.
- A summary card is docked in a corner in screen pixels. The planner tries each corner and
  zooms out in small steps until the card covers no object or label.

### The reader's camera and tracing

- The reader's zoom and pan sit on top of the planned framing and never change it: a factor
  from 0.5× to 4× (1× is the planned framing), and a pan that keeps the view's
  centre inside the bounds of the step's scene. The summary card and the stage buttons
  stay put in screen pixels; pills and labels are part of the scene and scale with it.
- Wheel, pinch and drag follow the pointer at once: the point under the pointer stays under
  it. The buttons and `+`/`-` zoom by 1.5× around the middle in 220 ms; double-click on an
  object (centre it at 2× or more), double-click on the floor and Fit ease over 360 ms.
  Every eased move is cubic in-out; with reduced motion they all jump.
- A step change eases the reader's view back to the planned framing over the same 820 ms as
  the planned camera move. Replay and a change of layout jump back at once.
- Tracing dims everything outside the traced object, its links and its neighbours (or the
  traced link and its two ends) to 30% opacity in 150 ms, and draws the traced links slightly
  heavier (2.8 px instead of 1.9). Dots and arrival marks take the state of the link they are
  on, so a dot that moves on to an untraced link dims. With reduced motion the change is
  immediate.
- Tracing only sets classes on the outer group of each object, link, label and dot; the
  transitions animate the opacity of inner groups. The two never touch the same property, so a
  trace cannot disturb a transition, and an object that enters later takes the trace's state
  when it is created.

### Numbers and text around the stage

- A metric counts up to its new value over 900 ms, flashes a soft ring and hops 2 px.
- The explanation pane's blocks slide in 36 px from the direction of travel, 30 ms apart,
  360 ms each, while the old content fades out in 150 ms. Beside the picture the pane does
  not change size while they do, and Back and Next do not move (except on a try step, whose
  options are not counted in the pane's height).
- A running number the step changed stays tinted green until the next step.
- A bubble fades in over 320 ms once its object has landed and finished changing, and fades
  out in 200 ms when the step no longer has it. It never moves while it is shown.
- The progress line in the step strip eases to the new position in 0.7 s.
- A value that is new on the step eases in over 450 ms from 4 px below: a legend entry when
  the scene starts moving its kind of packet, the count of goals when it rises. A chip's tint
  eases over 300 ms.
- The chapter tag follows its block in from 14 px to the right, 360 ms, starting 210 ms after
  the step changes.
- A goal reached on this step pops its checkmark from 40% size on the overshooting curve
  (`cubic-bezier(.34, 1.56, .64, 1)`, 420 ms).
- In a collection, the outline item a search result led to flashes amber once, for 1.6 s.
- UI easing is one curve everywhere, `cubic-bezier(.2,.7,.2,1)`, with 150–450 ms durations.
  A second, overshooting curve is reserved for things that pop.

### Dark mode

Dark mode is a deep navy page (`#111929`) with cool off-white ink (`#dae1ef`) and a blue
floor grid. Objects on the stage keep light faces, one step deeper than in light mode, with
dark text and glyphs on them (`--face-ink`), so they stand out from the navy floor. Pills,
cards and tags turn navy with light text. A dimmed object is washed with slate (`--dim`),
not with the floor colour. Shadows become black.

The page opens in the system's theme. The reader can fix it to light or dark with the theme
button, which the shell draws on every page.

## Flat board stage (tables walkthroughs)

For rows, not machines: tables, the screen that shows them and the code between. Plain
inline SVG and one `requestAnimationFrame` loop, like the isometric stage, in the same
language: paper, ink outlines, hard offset shadows, the engine's monospace, its tones and
glyphs. Nothing is projected; one grid unit is 20 px, and a node's `x`, `y` is its top left
corner. `assets/walkthrough-tables.html` implements it with these values.

### What is drawn

- **Floor:** a faint 20 px grid with a stronger line every fifth, so distances read at a glance.
- **Zone:** a dashed rounded area (radius 14) with its name in 10.5 px capitals at the top
  left. Zones say where a thing lives: the database, the result of this query, the app.
- **Table card:** paper, a 1.4 px ink outline, a 3 px hard shadow, radius 12. A 24 px tile
  in the table's colour holds its glyph; then the name (13.5 px, bold), a count badge, a
  rule, the column names in 9.5 px capitals and the rows: 26 px tall, 5 px apart, 12 px text.
- **Key chip:** a cell of a key column is a small rounded chip. One value of one key has
  one colour wherever it appears, so the eye joins `person_id 3` to `id 3` before a line
  does. Eight pastel colours; the value is always written in the chip, so colour is never
  the only signal. A missing value is a dashed `NULL` chip.
- **App window:** three dots and an address bar, a heading, a line under it, optional
  filter chips (the active one inked), then item cards: a round avatar letter, a title, a
  smaller line, a value at the right. An optional footer is a label with one value.
- **Note:** a dashed card of "label → value" lines, for a count that belongs to no table.
- **Bubble:** a rounded pill pinned 11 px above a node with a short tail: a tick on green
  (ok), a triangle on amber (warn), an "i" on blue (info), then at most eight words.

### State on the row

Each state has a shape of its own as well as a colour, and all four survive a greyscale print.

| State | Drawing | Use it for |
|---|---|---|
| none | pale fill, thin outline | a row that is simply there |
| `picked` | the table's colour, a 1.9 px outline, a hard shadow, bold text | the rows this step is about |
| `dim` | no fill, a faint outline, grey text, chips at half strength | rows this step has set aside |
| `new` | the table's colour and a green plus mark at the right corner | a row just written or produced |
| `gone` | dashed outline, grey text, a red line through it; not counted in the badge | a row just removed |

The app has three states: `empty` (a dashed box that says nothing is loaded), `loading`
(grey placeholder cards that pulse) and `filled` (its cards). Show `loading` only between
the request and the answer.

### Links

- Thin curves (1.8 px) with a small dot at the start and an arrowhead at the end, drawn
  over the cards, each on a 5 px casing in the floor's colour so it reads over floor and
  card alike.
- Three kinds, told apart by their dashes, not their colour: `key` solid (this row points at
  that row), `feed` dashed (this result row becomes that card), `scan` dotted and marching
  (rows being read).
- A link leaves the side of its start that faces its end and arrives level. When one end
  sits above the other it goes round their right sides, never through what lies between.
- `"dot": true` sends an amber dot along the link, about once every 1.5–2 s, for as long as
  the step is shown. Give dots to the links the step is about, not to all of them.
- Put two tables whose rows point at each other side by side, 3–4 units apart, so the links
  have room to fan out. More than about eight links in one step is a tangle: pick rows first.

### Motion

Moving to a step redraws the board; what the step before did not have comes in, in this order.

| What | How | When | Duration |
|---|---|---|---|
| zones, cards | fade and rise 5 px | first, 70 ms apart | 380 ms |
| rows | pop in (rise 5 px, scale from 0.94, slight overshoot) | after the cards, 70 ms apart; the count badge counts up meanwhile | 300 ms |
| picked or removed rows | one green ring that widens and fades | with the rows | 750 ms |
| links | drawn from their start; the arrowhead appears at the end, then the dots start | after the rows, 110 ms apart | 480 ms |
| app cards | pop in | after the links, 90 ms apart | 320 ms |
| bubbles | drop in from 6 px above | last, 120 ms apart | 300 ms |
| what has left | fades out with the old drawing | at once | 200 ms |

In the page around the board, the band behind the highlighted code lines slides to the new
lines (400 ms), a phase that has just run eases in, new rows of the result card rise in
after the board's rows, and the explanation slides as in a step story.

Pause stops all of it on one clock, the travelling dots and the marching dashes included.
Replay shows the step before at once and plays the arrival again. With reduced motion the
board is drawn settled: no entrances, no dots, no marching, and the code band moves at once.
The sheet's stills are the same settled drawing.

### Camera

One framing for the whole walkthrough: everything any step shows, with 12 px around it, at
no more than 1.25×. The board therefore never moves between steps; only its contents
change. The reader's camera is the isometric stage's: drag to pan, the wheel (in the
desktop layout) or a pinch to zoom from 0.5× to 4×, `+` `-` `F` and three buttons, a
double-click to zoom in on a point or back out. A step change returns to the whole board.

On a phone the board keeps a scale of at least 0.72 and scrolls sideways, and each step
scrolls it to what that step changed. Elsewhere on a page that scrolls, the board is as tall
as its shape needs at the width it has.

### Taste, with numbers

- Reading order follows the data: the database at the left, the result beside or under it,
  the app at the right. The reader's eye then moves the way the rows do.
- Keep the board near 50 × 26 units. At about 1,100 px of page width that draws 12 px row
  text at 8–9 px; larger boards push it under 8 px, which the checks note.
- At most four tables and one app. Three to six rows a table: enough to show a pattern, few
  enough to read every cell.
- One table, one colour, for the whole collection; grey for a result, whose cells borrow the
  colours of the tables they came from (`from`).
- One or two bubbles a step, each a count the board itself shows.
- The code card shows about four lines at the smallest desktop size before it scrolls; it
  scrolls to the highlighted lines by itself. Keep the code to about eight lines of 50 characters.

### Dark mode

These are the `paper` scheme's values; "Colour schemes" describes `clay`, whose dark board
has dark cards. The floor turns navy and the zones a slightly lighter navy with pale dashes and titles.
Table cards, the app window and notes stay light (`--fl-paper`), a step deeper than in light
mode, with dark ink on them, as objects do on the isometric stage. Links turn pale with a
navy casing. Bubbles, the code card and the result card follow the page: navy with light
text. Text on every one of these surfaces keeps a contrast of at least 4.5 to 1.

## Colour schemes

A scheme is a named set of colours for everything the engine draws: the page, both stages
and both templates, each in a light and a dark form. It changes colours and nothing else:
not the layout, not a drawing, not a meaning. A walkthrough chooses one with `"scheme"`, a
collection sets the one its walkthroughs get when they name none, and the reader's theme
button picks light or dark within it.

A scheme is independent of the template. Every scheme is built and checked for the
isometric stage and the flat board alike, so `story` in `clay` and `tables` in `paper` are
as much a part of the set as the other two combinations.

| Scheme | Light | Dark | What stands out |
|---|---|---|---|
| `paper` (default) | warm paper `#f3eadf`, brown-black ink, pastel objects | deep navy `#111929`; objects, tables and the app window stay light | soft; a pale green marks the primary button and the current step |
| `clay` | cool stone `#f3f0e9`, near-black ink `#1f1d1a` | warm charcoal `#141311`; isometric objects stay light, the flat board's cards turn dark with pale outlines | one coral accent `#e8714f` on the primary button, the current item and step; teal as its blue, amber for highlights; the code card is dark in both themes |

`clay` follows the palette of [Well-Structured Queries](https://well-structured-queries.vercel.app)
(see `TEMPLATE-REFERENCES.md`): its page, surfaces, ink, coral, teal, amber, status colours
and code card. The six object colours, the tone pairs and everything on the isometric stage
are derived to sit with those.

### Choosing one

Choose the scheme for the reader and the setting, apart from the template, and say in one
line why. `paper` is quiet and suits long reading, teaching material and a bright room.
`clay` has more contrast and one strong accent; it suits product and engineering subjects,
a page shown beside code or a dark interface, and a set that wants to look like a tool. A
collection may keep one scheme, so the reader learns the page once, or give one walkthrough
another to set it apart; both are fine when it is a choice.

What does not change with the scheme:

- **A colour's meaning.** `blue`, `orange`, `yellow`, `green`, `violet` and `gray` are roles.
  A scheme decides what its blue looks like (in `clay` it is a teal); the walkthrough keeps
  one colour per kind of thing across the collection.
- **A tone's meaning.** Green is fine, amber a warning or a highlight, red trouble, in
  every scheme.
- **Contrast.** Text is at least 4.5:1 on its surface.

### How a scheme is built

`engine/schemes.css` holds one block pair per scheme, `:root[data-scheme="clay"]` and
`:root[data-scheme="clay"][data-theme="dark"]`, and its header lists every variable a scheme
must set with what it colours: 156, in four groups (the shell, the isometric stage,
the flat board, the tables page). `paper` is not in that file; it is the values in the
engine's own stylesheets. The shell sets `data-scheme` on `<html>` while a walkthrough is
shown and removes it for `paper`.

To add a scheme:

1. Copy a whole scheme in `schemes.css`, both blocks, and rename it. Start from five
   decisions: the page and its two surfaces, the ink, one accent, and how the six object
   colours relate to the accent. Derive the rest: each object colour needs a pale and a
   deeper value (top and side of an isometric object; a picked row and a glyph tile on the
   flat board), each tone a background and a text colour.
2. Decide the dark form's cards. Isometric objects must stay light in dark mode, because
   their sheen and bevels are white; the flat board's cards may be light (`paper`) or dark
   (`clay`), as long as `--fl-ink`, the chips and the table colours follow.
3. Add the name to `SCHEMES` in `diorama.js` and a row to `catalogue.md` and to the table above.
4. Run `python3 tools/check-schemes.py -v`. It fails on a missing variable, on one set for
   one theme only, and on any of about 130 text-on-surface pairs under 4.5:1, in either theme.
5. Look at it: one `story` and one `tables` walkthrough, light and dark, and their sheets.
   The check measures contrast, not whether two table colours can be told apart or whether
   the accent fights the red of trouble.

`paper` itself has ten pairs under 4.5:1 (its secondary text on the page and cards, the
number of the current item, three second lines on dark-mode objects). They are pinned in
the check at their measured values and kept, so that existing pages do not change; a new
scheme gets no such allowance.

## Network trace stage (trace walkthroughs)

The same ideas with a different subject: devices on an isometric floor, packets travelling
between them, and a decoder for each packet.

- **Devices are drawn procedurally** from isometric boxes with three gradient faces and a
  single stroke colour (bodies 1.6–2.3 px, details 0.6–1.5 px): a router with an antenna, a
  rack of three slabs with LED strips, a tower with drive bays, a laptop, a cloud made of
  overlapping circles clipped to their union.
- **One engine drives everything.** A lesson is a flat list of events: send a packet, show
  nodes, move the camera, attach a note, rename a node, type a URL, render a page. Play runs
  them with fixed gaps (450 ms, 1100 ms between phases). Step runs exactly one. A single
  pausable, speed-aware clock is used by every animation, so pause and 0.5–2× speed apply to all.
- **One state object feeds every panel.** Each packet is past, current or future. The network
  view, the sequence diagram, the table, the phase list and the info panel all render from it.
- **Packets have presence.** A core dot with a halo, three fading ghost dots trailing behind,
  and a small tag above naming the message. Each node bobs 5 px as a packet passes through. The
  destination gets an expanding ring. The link in use lights up with marching dashes.
- **Each link is two lanes**, one per direction, so a request and its answer never overlap.
- **Nodes drop in** from 46 px above with a back overshoot (650 ms, 200 ms apart), after the
  camera has started moving (1100 ms, cubic in-out).
- **Loss and encryption are shown, not stated.** A lost packet falls off the line and a cross
  appears. An encrypted one carries a padlock.
- **The sequence view maps time to height** (3000 px per second), with minimum spacing between
  events and long gaps collapsed into a wavy break marked "x s later". Arrows draw themselves.
- **The decoder is generated from a builder.** Each field is declared with a name, a value, a
  writer that emits its bytes and a one-line note; the builder records which bytes belong to
  which field. That gives three linked views for free: a bar of layers sized by byte count,
  a field list, and a hex dump coloured by layer. Hovering a field lights its bytes and the
  reverse. Values that vary per capture carry an "e.g." badge.
- **Jumping to a step** snapshots the view, applies all earlier events instantly, then morphs
  from the snapshot, so even a jump is animated.

## 3D object stage (object labs and procedures)

Built with three.js. The hand-drawn look does not come from toon materials. It comes from
ordinary lit materials plus an ink-outline pass, a fixed three-quarter camera and paper
colours.

This section says what to build, not which calls to make. three.js renames and removes APIs
between releases, so check the documentation of the version in the project before writing
code. A stock "outline" effect that highlights a selected object is a different thing from
the ink look described here, which is a custom pass over depth and normals.

**Recommended, not required:** the `threejs-*` skills from
[CloudAI-X/threejs-skills](https://github.com/CloudAI-X/threejs-skills) give an agent the
current three.js API. If they are installed, read the ones that match the part you are
building before writing code; if they are not, carry on with the project's three.js
documentation.

| Part of the 3D stage | Skill |
|---|---|
| Fixed orthographic camera, render loop, render on demand | `threejs-fundamentals`, `threejs-performance` |
| Models from lathes, tubes and extrusions; instanced dashes | `threejs-geometry` |
| Printed labels drawn on a canvas; render targets | `threejs-textures` |
| The ink pass over depth and normals | `threejs-postprocessing`, `threejs-shaders` |
| Key light, sky light, shadow-only floor | `threejs-lighting`, `threejs-materials` |
| Clicking and focusing parts, camera controls | `threejs-interaction` |
| Drop-in and settle motion | `threejs-animation` |

### Camera and controls

- Orthographic camera at a fixed three-quarter angle: 36–45° around, 41–43° up. No
  perspective, so sizes stay comparable and the scene reads as a diagram.
- Pan by drag or WASD, zoom by wheel around the cursor, rotate in 90° snaps (Q/E), a top view
  (T) and a reset (R). Every camera move is eased (cubic in-out, 600–1100 ms).
- Render only when something changed, and pause when the canvas is off-screen.

### The ink look

- Render the scene's normals and depth to a texture, then run a full-screen pass that draws
  a dark line wherever depth jumps (a silhouette) or the normal turns sharply (a crease).
  Line width about 1.3–2.1 screen pixels, scaled a little with zoom. Giving each mesh an id
  and drawing a line where the id changes makes outlines between touching objects reliable.
- Glows, moving dashes, the floor and particles are kept out of the ink pass.
- Materials are plain standard materials in warm colours with moderate roughness, lit by one
  soft sky light and one key light, with a faint studio environment for reflections.
- Shadows: a transparent floor that only receives shadow (warm brown, about 30% opacity,
  heavily blurred), plus a soft dark blob under small props.
- The floor is a shader grid that fades in an ellipse around the camera target, or, for an
  outdoor scene, a drawn paper map with contour lines.

### Models are code

- Every model is built from primitives in code: lathes for bulbs and domes, tubes along
  curves for wires and leads, extruded rounded rectangles for boards, cylinders, boxes and
  capsules. No model files are loaded.
- Printed detail (a battery wrapper reading "3 V", breadboard holes, a switch plate, bark) is
  drawn on a canvas at run time and used as a texture.
- Lesson thumbnails are rendered by the same renderer into an off-screen target.

### Motion

| What | How | Reference values |
|---|---|---|
| a part appears | drops from above while popping to full size with an overshoot | 720 ms; parts 130 ms apart |
| a wire appears | start cap pops, the tube draws along its length, end cap pops | 620 ms for the tube |
| a part leaves | shrinks and sinks | 420 ms |
| a part is moved by a control | slides with a small hop | 800 ms |
| current flows | small bright capsules travel along the wire, faster with more current | fade in 400 ms |
| a lamp lights | emissive brightness plus an additive glow sprite, both tied to the solved current | per frame |
| something fails | a puff of grey smoke sprites rising | about 2 s |
| a prop is set down (procedure) | falls with a bounce; three dust puffs at first contact; its shadow returns on landing | 0.4 s, props 25–100 ms apart |
| the world loads | scenery pops up back to front | 0.38 s each over 0.75 s |

### Callouts that follow the object

- Label cards are HTML laid over the canvas at designed positions. A dashed SVG leader runs
  from the card's edge through a short stub to the part, ending in a small ring. The part's
  position is re-projected to the screen after every render, so the leader follows the
  object as the camera moves.
- When the reader leaves the home view, cards fade out and small pills take their place next
  to each part. Each pill tries six positions and takes one that overlaps nothing.
- The home framing fits the scene while keeping it clear of the cards.

### One state drives every view

An experiment is one object with its parameters, a `solve` function, and functions that
produce the schematic, the maths text and the callouts. A control changes a parameter; the
3D scene, schematic, formula, chart and readout pills are all re-derived from the same solved
values. While powered, `solve` runs every frame to drive the dashes, lamp and meters.

## Rules for motion

- **Motion must mean something.** A dot is a message. A drop is "this is new". A pulse is
  "this is the problem". A flash is "this number changed". Nothing moves for decoration.
- **What did not change does not move.**
- **Entrances have weight; exits are quick.** Enter about 650 ms with overshoot, exit about
  400 ms.
- **Stagger, never simultaneous.** 100–200 ms between objects; links after their endpoints.
- **One clock.** Pause, replay and speed must affect every animation.
- **Ambient motion is slow and small.** Loops of 0.9–3.2 s, opacity or a few pixels, and one
  loop per object.
- **Respect reduced motion.** Switch scenes instantly, show a flow as static arrows and a
  motion as its resting drawing, and skip one-shot effects such as the shake. The
  sheet's stills use the same static arrows.

## Build order

When building a new stage, add these in order and stop when it is good enough for the purpose.

1. Projection, floor grid with fade, layer groups.
2. The layered block, the palette and the ink outline.
3. Sticker pills for labels and tags.
4. Links clipped to outlines, with arrowheads and styles.
5. Enter, change and exit transitions with the drop-in.
6. Camera fitted to content and eased.
7. The dot loop with arrival rings.
8. State drawings: gauge, glow, failed, dimmed.
9. Label placement by scored candidates.
10. Counting numbers, chip flash, sliding explanation text.
11. Spotlight on what changed; summary card docking.
12. Dark mode and reduced motion.
