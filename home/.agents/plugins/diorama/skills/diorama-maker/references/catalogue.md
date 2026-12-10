# Catalogue

Everything the engine holds that a walkthrough is put together from: templates, the stages
they draw on with their components, and colour schemes. They are pre-defined sets to mix
from. Adding a template, a stage or a scheme means adding one entry here.

## Two separate choices

A walkthrough makes two choices, and they do not depend on each other:

- **the template:** the layout of the page and the components of the picture (`"template"`);
- **the scheme:** the colours (`"scheme"`).

Any scheme works with any template. `clay` is not "the tables look" and `paper` is not "the
story look". Choose each for the subject and the reader of this walkthrough; a collection
may mix templates and mix schemes from one walkthrough to the next. Mix freely, and say in
one line which template and which scheme you chose and why. Use what the user names.

Three constraints stay, because they are about meaning, not taste:

- **One colour per kind of thing** across a collection: a node or a table that is blue in
  one walkthrough is blue in the next, in whatever scheme.
- **Tones keep their meanings** in every scheme: green is fine, amber is a warning or a
  highlight, red is trouble.
- **The contrast rule:** text has a contrast of at least 4.5:1 on its surface. Every scheme
  in the engine is checked for it; do not override a scheme's colours in a walkthrough.

## Templates

| `template` | Stage | Page | Suits |
|---|---|---|---|
| `story` (default) | `iso` | Running numbers, the stage with the explanation beside it, a legend, try steps, a step strip | Why a system behaves as it does: who talks to whom, where the time goes, what breaks. 8–14 steps. Format: `walkthrough-schema.md` |
| `tables` | `flat` | The board, a code card and a result card under it, the explanation beside it, a one-line step strip | Data that moves: a query and its result, a join, a write that changes a screen. 5–8 steps. Format: `tables-schema.md` |

Both take `"explain": "inside"` (panes on one surface in one card) or `"side"` (separate
cards). A template draws on its own stage: the components of one stage cannot be placed on
the other.

## Stages and their components

### `iso`: the isometric stage

An illustrated floor seen from above at an angle. Drawn as described in `visual-craft.md`,
"Illustrated diagram stage".

| Component | Data | What it is for |
|---|---|---|
| Block | node `type: "block"` | a machine or a service |
| Store | `db` | stored data, with a fill level |
| Device | `device`, `form: "phone"` or `"reader"` | a laptop, a handset, a wall unit |
| Person | `actor`, `look`: `person`, `figure`, `attacker`, `robot` | someone, or a program acting on its own |
| Building | `building`, `form`: `office`, `bank`, `house` | a place or an organisation |
| Crowd, queue | `crowd`, `queue` | many people; items waiting |
| Zone | `zone` | a dashed floor area that groups nodes |
| Link | `links`, styles `dashed`, `off`, `cut`, `beat`, `infected`, `tunnel`; a `badge` | a connection and its condition |
| Moving dots and objects | `flows`, kinds `request`, `response`, `heavy`, `signal`, `write`, `message`, `sealed`, `key`, `file`, `poison`; a travelling `label` | what travels, and how much |
| State on an object | `load` (gauge), `glow`, `failed`, `dim`, `tags`, `motion`, `hit` | how busy, in trouble, failed, what it is doing |
| Summary card, bubble | `panel`, `bubble` | the running sum; one note beside one object |

### `flat`: the flat board

A flat canvas on a grid. Drawn as described in `visual-craft.md`, "Flat board stage".

| Component | Data | What it is for |
|---|---|---|
| Zone | `zones` | a dashed area with a title: the database, the result, the app |
| Table | `tables`: columns, rows, a count badge | rows the reader can read one by one |
| Key chip, NULL chip | a column's `key`; a `null` value | matching keys share a colour; a missing value |
| Row state | `state`: `picked`, `dim`, `new`, `gone` | the rows a step is about, sets aside, writes, removes |
| App window | `apps`: address bar, heading, filter chips, cards, footer; `empty`, `loading`, `filled` | the screen that shows the data |
| Note | `notes` | a small count that belongs to no table |
| Link | `links`, kinds `key`, `feed`, `scan`; a travelling `dot` | one row points at another; a row becomes a card; rows being read |
| Bubble | `bubbles`, tones `ok`, `warn`, `info` | a short count pinned above a node |

Beside the board, the `tables` template adds the **code card** (lines, a band on the lines a
step is about, phases) and the **result card** (one table mirrored).

## Colour schemes

Set `"scheme"` in a walkthrough, or in `collection.js` for every walkthrough that names
none. Each scheme has a light and a dark form; the reader's theme button picks between them.
`visual-craft.md`, "Colour schemes", says how a scheme is built and how to add one.

| `scheme` | Look | Suits |
|---|---|---|
| `paper` (default) | Warm paper, brown ink, pastel objects, a green accent; dark: deep navy with light objects | Reading at length, teaching material, anything printed or projected in a bright room |
| `clay` | Cool stone, near-black ink, one coral accent with teal and amber beside it, a dark code card in both themes; dark: warm charcoal, and dark cards on the flat board | Product and engineering subjects, pages shown next to code or a dark interface, a collection that wants one strong accent |

## Adding to the catalogue

- A template or a stage: `templates.md`, "Adding a template or a stage". Add its row above
  and, for a stage, its component table.
- A scheme: `visual-craft.md`, "Colour schemes". Add its row above.
