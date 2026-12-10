# Tables walkthrough data format

The data shape of the `tables` template: numbered steps on the flat board, for a subject
where data moves through tables, code and an app screen (a query and its result, a join, a
form that writes a row, a cache that fills). Use the `story` template
(`walkthrough-schema.md`) when the question is why a system behaves as it does.

`assets/walkthrough-tables.html` renders exactly this format; `assets/example-tables.json`
(the same data as `assets/collection/walkthroughs/who-may-open.js`) is a complete
walkthrough that uses every part of it. `visual-craft.md`, "Flat board stage", explains how
the board is drawn and animated.

## What the page shows

- **The board:** a flat canvas on a faint grid that the reader can pan and zoom. It holds
  zones, table cards, an app window and notes at fixed places; links and bubbles come and go.
- **The code card:** the code, with the lines the step is about marked, and under it the
  phases in the order they run, lit as far as the step has got.
- **The result card:** one table, mirrored as an ordinary HTML table with its row count.
- **The explanation:** step number, chapter, title, two paragraphs, a callout, what changed,
  Back and Next, then the goals and the sources, collapsed.
- **The step strip:** one line, each step's number with its short name.

## Top level

These fields mean what they mean in a step story and follow the same rules
(`walkthrough-schema.md`, `wording.md`): `id`, `title`, `question`, `summary`, `minutes`,
`level`, `note`, `sources`, `goals`, `labels`, `explain`, `scheme`. A tables walkthrough has no
`metrics`, `legend`, `nodes`, top-level `links` or try steps.

| Field | Type | Rule |
|---|---|---|
| `template` | string | `"tables"` |
| `zones` | map id → zone, optional | dashed areas that group nodes: "Database", "Result", "App" |
| `tables` | map id → table | at least one. Every table that ever appears, with all the rows it ever holds |
| `apps` | map id → app, optional | browser-like windows; usually one |
| `notes` | map id → note, optional | small dashed cards of "label → value" lines |
| `code` | object, optional | the code shown in the code card. Without it the card is left out |
| `result` | string, optional | the id of the table mirrored in the result card. Without it the card is left out |
| `steps` | step[] | 5–8 steps. The last one changes a row and shows what that does to the screen, or is a `recap` |

An id is used once across `zones`, `tables`, `apps` and `notes`, and contains no `.`.

`scheme` chooses the colours and nothing else: `"paper"` (the default) or `"clay"`, as for
any template (`catalogue.md`). In `clay` the code card is dark in both themes. A table's
`color` keeps its name in every scheme; the scheme decides what that blue or orange looks like.

`explain` works as in a step story: `"inside"` (default) draws the explanation, the code
and the result as panes on one stage surface inside one card; `"side"` draws each as a card
of its own. The places are the same either way: the explanation in a column beside the
board, the code and the result under the board. On a narrow page they follow the board in
that order.

Labels this template adds to those of the step story (`goals`, `strip`, `changes`, `next`,
`back`, `restart`, `chapters`, `sources`, `sourced`, `assumed`):

| Key | Default |
|---|---|
| `code` | "Code" (the code card's heading when `code.label` is not given) |
| `result` | "Result" |
| `phases` | "Runs as" |
| `notRun` | "not run yet" (the result card while its table is not on the board) |

### Positions

`x` and `y` are a node's **top left corner** in grid units of 20 px; `x` runs right and `y`
runs down. A node never moves between steps, and no card changes size: a table card is as
tall as the most rows any step gives it, an app window as the most cards.

Sizes to plan with (the checks report any overlap):

- **Table:** as wide as its columns need (about 7 px a character plus 16 px between
  columns, at least the width of its name and count badge); 64 px of header plus 31 px a
  row plus 5 px. Four rows are about 10 units tall.
- **App:** `w` grid units wide (default 16, at least 10); 80 px of window bar and heading,
  28 px of filter chips if it has any, 46 px a card (room for at least 2), 34 px of footer
  if it has one.
- **Note:** as wide as its longest line; 36 px plus 17 px a line.
- **Bubble:** 26 px tall, centred 11 px above its node. Leave 2.25 units between a zone's
  top edge and a node that will carry a bubble, and keep the bubble clear of the zone's
  title at the top left.

The camera frames everything any step shows, once, so the board holds still from step to
step. Keep the whole board near 50 × 26 units: wider or taller and its text is small at the
default framing (the reader can zoom, and the checks note it under 8 px).

### Zone

```json
"db": { "x": 0, "y": 0, "w": 30, "h": 25.25, "label": "Database" }
```

`w`, `h`: extent in grid units. `label` is drawn in small capitals at the top left. A node
sits wholly inside a zone or wholly outside it.

### Table

```json
"permissions": {
  "x": 15, "y": 2.25, "label": "permissions", "glyph": "key", "color": "green",
  "columns": [{ "id": "id" }, { "id": "person_id", "key": "person" }, { "id": "door_id", "key": "door" }, { "id": "ends" }],
  "rows": {
    "g1": { "id": 1, "person_id": 1, "door_id": 1, "ends": null },
    "g4": { "id": 4, "person_id": 3, "door_id": 2, "ends": "2026-12-31" }
  }
}
```

| Field | Rule |
|---|---|
| `label` | the table's name, as the code spells it. Default: its id |
| `glyph` | `table` (default), `rows`, `screen`, or a glyph name from `walkthrough-schema.md` |
| `color` | `blue` \| `orange` \| `yellow` \| `green` \| `violet` \| `gray` (default). One colour per table, kept for the whole collection. It tints the glyph tile and a picked row, the table's name in the code, and cells taken `from` it |
| `columns` | list of `{ id, label?, key?, from? }`, or just the id as a string. `label` defaults to the id and is shown in capitals |
| `columns[].key` | the name of a key, such as `"person"`. Every cell of a column with a key is drawn as a chip, and one value of one key has one colour in every table: `people.id` and `permissions.person_id` both carry `"key": "person"`. At most 8 different key values in a walkthrough, or colours repeat |
| `columns[].from` | a table id. The cell is tinted with that table's colour: for a result table, to show which table each column came from |
| `rows` | map row id → `{ column id: value }`. Row ids are stable and are how scenes, links and cards name a row. `null` (or a missing value) is drawn as a dashed `NULL` chip |
| `unit` | the word in the count badge, singular. Default `"row"` ("4 rows") |
| `empty` | the words in a table that holds no rows. Default "no rows yet" |
| `w` | optional minimum width in grid units |

The count badge is counted by the board from the rows the step shows (removed rows left
out), so it cannot disagree with them.

### App

```json
"screen": {
  "x": 32, "y": 12.5, "w": 14, "color": "blue",
  "url": "access.example/admin/doors", "heading": "Door access", "sub": "Lab A",
  "chips": ["All doors", "Lab A"],
  "footer": { "label": "People with access" },
  "items": {
    "i1": { "title": "Ada", "sub": "Lab A", "value": "no end date", "row": "access.r1" }
  }
}
```

| Field | Rule |
|---|---|
| `url`, `heading`, `sub` | the address bar, the screen's heading and the line under it |
| `chips` | optional filter chips. The first is the active one unless a scene names another |
| `footer` | optional: `{ "label": "..." }`. A scene gives its value |
| `items` | map item id → card: `title`, `sub`, `value` (at the right), `avatar` (a letter; default the title's first), `color`, and `row`, the row that feeds the card, as `"<table>.<row>"` |
| `empty` | the words of the empty state. Default "nothing loaded yet" |
| `w`, `h` | width (default 16) and minimum height in grid units |

### Note

```json
"work": { "x": 15, "y": 14, "label": "Work for one query", "lines": [{ "label": "rows read", "value": "4" }] }
```

A place for a running count that belongs to no table. A `null` value is drawn as `—`.

### Code

```json
"code": {
  "language": "sql", "label": "The screen's query",
  "lines": ["SELECT people.name, doors.name AS door,", "       permissions.ends", "FROM permissions"],
  "phases": [{ "id": "from", "label": "FROM" }, { "id": "join", "label": "JOIN" }]
}
```

`lines` is the code, one string per line, at most about 50 characters each and about 8
lines. Words in capitals are drawn as keywords, quoted text as strings, numbers as numbers,
`--` and `//` comments as comments, and a table's id in that table's colour. `phases` is
optional: the parts of the code in the order they run, which need not be the order they are
written in.

## Step

`short`, `chapter`, `title`, `body` (two paragraphs), `callout` and `changes` are those of a
step story, with the same budgets. A step has no `metrics` and no `try`.

```json
"scene": {
  "show": ["db", "people", "doors", "permissions", "out", "access", "client", "screen"],
  "rows": { "access": ["r1", "r2"] },
  "state": { "permissions.g2": "picked", "permissions.g1": "dim", "access.r1": "new" },
  "links": [
    { "from": "permissions.g2", "to": "people.p1", "kind": "key", "dot": true },
    { "from": "access.r1", "to": "screen.i1", "kind": "feed" }
  ],
  "apps": { "screen": { "state": "filled", "chip": "Lab A", "sub": "Lab A · 2 people", "items": ["i1", "i2"], "footer": "2" } },
  "notes": { "work": { "lines": [{ "label": "rows read", "value": "4" }] } },
  "bubbles": [{ "at": "screen", "text": "2 rows → 2 cards", "tone": "ok" }],
  "code": { "lines": [4, 5], "phases": ["from", "join"] }
}
```

Each scene is complete in itself: nothing carries over from the step before.

| Key | Rule |
|---|---|
| `show` | ids of the zones, tables, apps and notes on the board in this step |
| `rows` | map table id → the row ids the table holds, in order. A shown table that is not listed holds every row it declares, in declared order; `[]` is an empty table |
| `state` | map `"<table>.<row>"` → `picked` (the rows this step is about: heavy outline, the table's colour, a shadow) \| `dim` (not involved: no fill, grey text) \| `new` (just written or produced: a plus mark) \| `gone` (just removed: dashed, struck through, not counted). A row with no state is drawn plainly |
| `links` | list of `{ from, to, kind, dot }`. An end is a row (`"<table>.<row>"`), a card (`"<app>.<item>"`) or a whole node. `kind`: `key` (solid: one row points at another) \| `feed` (dashed: a result row becomes a card) \| `scan` (dotted and marching: rows being read). `"dot": true` sends a dot along the link for as long as the step is shown |
| `apps` | map app id → `{ state, items, sub, chip, footer }`. `state`: `empty` (default: nothing asked for yet) \| `loading` (grey placeholders) \| `filled` (the cards in `items`, in order). `sub` replaces the app's own; `chip` names the active filter chip; `footer` is the footer's value |
| `notes` | map note id → `{ lines }`, to show other lines than the note's own in this step |
| `bubbles` | list of `{ at, text, tone }`: a short note pinned above the table, app or note `at`, at most one per node. `tone`: `ok` (green, a tick) \| `warn` (amber, a triangle) \| `info` (blue; the default). At most 8 words, usually a count: "2 rows → 2 cards", "1 row deleted" |
| `code` | `{ lines, phases, text }`. `lines`: the 1-based line numbers this step is about. `phases`: the ids of the phases that have run by now. `text`: other lines to show in the code card in this step only (a `DELETE` between two runs of the query); `lines` then counts those |

A link leaves the side of its start that faces its end. When one end sits above the other
(a result row over the card it feeds), it goes round their right sides, so leave about 2
units free to the right of both.

## Consistency rules

1. Every id a scene, a link, a card's `row`, a column's `from`, a goal or `result` names
   exists, and no id is used twice.
2. A link and a bubble are attached only to things the step shows: the node is in `show`,
   the row is in the table's rows, the card is in the app's `items`.
3. A card's feeding row is shown in every step that shows the card.
4. Highlighted lines and phases exist in the code that step shows.
5. The board agrees with itself: a `filled` app has cards, and no other state lists any; a
   bubble that states a count ("2 rows", "2 rows → 2 cards") states the count the board shows.
6. Nothing overlaps at the reference stage size (960 × 540 px): cards, bubbles, zone
   titles. A node is wholly inside a zone or outside it. A node carries one bubble.
7. The key columns hold at most 8 different values.
8. Every number on the board, in a bubble and in the text is a `sources` claim or follows
   from them by arithmetic the reader could redo (`walkthrough-schema.md`, "Sources").
   Invented rows are `assumption` entries: say how many rows each table holds.

## What the page checks

The page checks rules 1–7, the `sources` entries, the `scheme` name and the shape of every field when the
walkthrough loads, prints the findings to the console once and lists them on the sheet,
with the same two levels as a step story: a **warning** (`[diorama] <id>: …`) breaks a
rule and must be fixed; a **note** (`[diorama] note: <id>: …`) exceeds a budget or a
guideline. A field of the wrong type is a warning that names the step and the field, and
the page draws the rest without it.

Notes are raised for:

- a step (other than a `recap`) whose body is not exactly 2 paragraphs, or a paragraph over
  40 words; `short` over 2 words, a title over 8 words, `changes` over 3 lines;
- a bubble over 8 words;
- a step whose board and code are the same as the step before;
- a board so large that its smallest labels are under 8 px at the reference stage size;
- a walkthrough with neither `sources` nor `note`.

The checks do not cover facts, numbers in the prose, whether the highlighted lines are the
ones the step is about, whether "what changed" matches the board, or transitions.

## The sheet

`#/<id>/sheet` shows one tile per step: `n · short · chapter`, the title, a still of the
settled board at the reference size, the highlighted code lines with the phases that have
run, the result table's rows, and the word counts. Each still carries the same text
description as the reader's board. Review it as you would a story's sheet
(`walkthrough-schema.md`, "The sheet").

## Keys and links

`←` `→` step, `R` replay, `Space` pause, `+` `-` zoom, `F` fit the board. Dragging pans the
board; a double-click zooms in on a point, or back out to the whole board. Every step has
its own address, `#/<id>/<n>`.
