Diorama.walkthrough({
  "id": "who-may-open",
  "template": "tables",
  "scheme": "clay",
  "title": "Three Rows, One Card",
  "question": "How many rows does it take to put one name on the door access screen?",
  "summary": "Follow one permission row through a join of three tables to a card on the door access screen.",
  "minutes": 5,
  "level": "beginner",
  "note": "The tables and names are invented. A real database may read the tables in another order; the result is the same.",
  "sources": [
    {
      "claim": "A SELECT is worked out as FROM and JOIN first, then WHERE, then the SELECT list.",
      "kind": "data",
      "source": "PostgreSQL documentation, SELECT, Description",
      "url": "https://www.postgresql.org/docs/current/sql-select.html"
    },
    {
      "claim": "A join pairs rows of two tables whose values match the ON condition.",
      "kind": "data",
      "source": "PostgreSQL documentation, 2.6 Joins Between Tables",
      "url": "https://www.postgresql.org/docs/current/tutorial-join.html"
    },
    { "claim": "The example database holds 4 people, 3 doors and 4 permissions.", "kind": "assumption", "source": "Invented for this walkthrough" },
    { "claim": "2 of the 4 permissions are for Lab A.", "kind": "assumption", "source": "Invented for this walkthrough" },
    { "claim": "Chloe's Lab A permission ends on 2026-12-31; Ada's has no end date.", "kind": "assumption", "source": "Invented for this walkthrough" },
    { "claim": "The door access screen draws 1 card for each result row.", "kind": "assumption", "source": "How this example screen is written; a real one may page or group rows" }
  ],
  "goals": [
    { "text": "What a key is and where it points", "step": 0 },
    { "text": "What JOIN does with matching keys", "step": 2 },
    { "text": "Why WHERE drops rows the tables keep", "step": 3 },
    { "text": "How many rows make one result row", "step": 4 },
    { "text": "Why the screen changes when a row does", "step": 6 }
  ],
  "zones": {
    "db": { "x": 0, "y": 0, "w": 30, "h": 25.25, "label": "Database" },
    "out": { "x": 31, "y": 0, "w": 18, "h": 9.5, "label": "Result" },
    "client": { "x": 31, "y": 10.25, "w": 18, "h": 15, "label": "App" }
  },
  "tables": {
    "people": {
      "x": 1, "y": 2.25, "label": "people", "glyph": "users", "color": "blue",
      "columns": [{ "id": "id", "key": "person" }, { "id": "name" }, { "id": "team" }],
      "rows": {
        "p1": { "id": 1, "name": "Ada", "team": "Engineering" },
        "p2": { "id": 2, "name": "Ben", "team": "Facilities" },
        "p3": { "id": 3, "name": "Chloe", "team": "Research" },
        "p4": { "id": 4, "name": "Dev", "team": "Sales" }
      }
    },
    "doors": {
      "x": 1, "y": 13, "label": "doors", "glyph": "door", "color": "orange",
      "columns": [{ "id": "id", "key": "door" }, { "id": "name" }],
      "rows": {
        "d1": { "id": 1, "name": "Lobby" },
        "d2": { "id": 2, "name": "Lab A" },
        "d3": { "id": 3, "name": "Server room" }
      }
    },
    "permissions": {
      "x": 15, "y": 2.25, "label": "permissions", "glyph": "key", "color": "green",
      "columns": [{ "id": "id" }, { "id": "person_id", "key": "person" }, { "id": "door_id", "key": "door" }, { "id": "ends" }],
      "rows": {
        "g1": { "id": 1, "person_id": 1, "door_id": 1, "ends": null },
        "g2": { "id": 2, "person_id": 1, "door_id": 2, "ends": null },
        "g3": { "id": 3, "person_id": 2, "door_id": 1, "ends": null },
        "g4": { "id": 4, "person_id": 3, "door_id": 2, "ends": "2026-12-31" }
      }
    },
    "access": {
      "x": 32, "y": 2.25, "label": "result", "glyph": "rows", "color": "gray",
      "columns": [{ "id": "name", "from": "people" }, { "id": "door", "from": "doors" }, { "id": "ends", "from": "permissions" }],
      "rows": {
        "r1": { "name": "Ada", "door": "Lab A", "ends": null },
        "r2": { "name": "Chloe", "door": "Lab A", "ends": "2026-12-31" }
      }
    }
  },
  "apps": {
    "screen": {
      "x": 32, "y": 12.5, "w": 14, "color": "blue",
      "url": "access.example/admin/doors",
      "heading": "Door access",
      "sub": "Lab A",
      "chips": ["All doors", "Lab A"],
      "footer": { "label": "People with access" },
      "items": {
        "i1": { "title": "Ada", "sub": "Lab A", "value": "no end date", "row": "access.r1" },
        "i2": { "title": "Chloe", "sub": "Lab A", "value": "until 2026-12-31", "row": "access.r2" }
      }
    }
  },
  "notes": {
    "work": {
      "x": 15, "y": 14, "label": "Work for one query",
      "lines": [{ "label": "rows read", "value": "4" }, { "label": "key lookups", "value": "8" }]
    }
  },
  "code": {
    "language": "sql",
    "label": "The screen's query",
    "lines": [
      "SELECT people.name, doors.name AS door,",
      "       permissions.ends",
      "FROM permissions",
      "JOIN people ON people.id = permissions.person_id",
      "JOIN doors ON doors.id = permissions.door_id",
      "WHERE doors.name = 'Lab A';"
    ],
    "phases": [
      { "id": "from", "label": "FROM" },
      { "id": "join", "label": "JOIN" },
      { "id": "where", "label": "WHERE" },
      { "id": "select", "label": "SELECT" }
    ]
  },
  "result": "access",
  "steps": [
    {
      "short": "Empty screen",
      "chapter": "setup",
      "title": "A screen with nothing on it",
      "body": [
        "Mina opens the door access screen and picks Lab A. The screen holds no names of its own. They live in three tables: people, doors and permissions.",
        "Look at <b>permissions</b>. Each row holds two numbers, a person and a door. A number that points at a row in another table is a <span class=\"term\">key</span>, and one key keeps one colour everywhere."
      ],
      "callout": { "kind": "tip", "text": "The dashed NULL under <b>ends</b> means no value: that permission has no end date." },
      "scene": {
        "show": ["db", "people", "doors", "permissions", "client", "screen"],
        "apps": { "screen": { "state": "empty", "chip": "Lab A" } }
      }
    },
    {
      "short": "Query",
      "chapter": "technique",
      "title": "The screen sends one query",
      "body": [
        "To fill itself, the screen sends the database one <span class=\"term\">query</span>: text that describes the rows it wants. The database starts at <code>FROM</code>, with the table the query names first.",
        "Watch the database read <b>permissions</b>: 4 rows. The screen shows grey placeholders while it waits, because nothing has come back yet."
      ],
      "changes": ["+ Result table, still empty", "+ Rows read: 4", "~ Screen is loading"],
      "scene": {
        "show": ["db", "people", "doors", "permissions", "work", "out", "access", "client", "screen"],
        "rows": { "access": [] },
        "apps": { "screen": { "state": "loading", "chip": "Lab A" } },
        "notes": { "work": { "lines": [{ "label": "rows read", "value": "4" }, { "label": "key lookups", "value": null }] } },
        "links": [{ "from": "permissions", "to": "access", "kind": "scan" }],
        "bubbles": [{ "at": "screen", "text": "waiting for rows", "tone": "info" }],
        "code": { "lines": [3], "phases": ["from"] }
      }
    },
    {
      "short": "Keys",
      "chapter": "technique",
      "title": "Each key finds its row",
      "body": [
        "<code>JOIN</code> follows the keys. For every permission row, the database finds the person whose id matches <code>person_id</code>, and the door whose id matches <code>door_id</code>.",
        "Follow the lines: 4 rows with 2 keys each make <b>8 lookups</b>. Each permission now has a name and a door beside it, but no row has been left out yet."
      ],
      "callout": { "kind": "insight", "text": "A join changes no table. It pairs rows whose keys match, only for this query." },
      "changes": ["+ 8 key links", "~ Key lookups: 8"],
      "scene": {
        "show": ["db", "people", "doors", "permissions", "work", "out", "access", "client", "screen"],
        "rows": { "access": [] },
        "apps": { "screen": { "state": "loading", "chip": "Lab A" } },
        "links": [
          { "from": "permissions.g1", "to": "people.p1", "kind": "key", "dot": true },
          { "from": "permissions.g2", "to": "people.p1", "kind": "key", "dot": true },
          { "from": "permissions.g3", "to": "people.p2", "kind": "key", "dot": true },
          { "from": "permissions.g4", "to": "people.p3", "kind": "key", "dot": true },
          { "from": "permissions.g1", "to": "doors.d1", "kind": "key", "dot": true },
          { "from": "permissions.g2", "to": "doors.d2", "kind": "key", "dot": true },
          { "from": "permissions.g3", "to": "doors.d1", "kind": "key", "dot": true },
          { "from": "permissions.g4", "to": "doors.d2", "kind": "key", "dot": true }
        ],
        "code": { "lines": [4, 5], "phases": ["from", "join"] }
      }
    },
    {
      "short": "Filter",
      "chapter": "technique",
      "title": "WHERE keeps Lab A",
      "body": [
        "<code>WHERE</code> tests each joined row and keeps those whose door is named Lab A. Rows that fail are dropped from this query; the tables keep them.",
        "<b>2 of 4</b> permissions point at door 2, so 2 stay lit. Ben's row and Ada's lobby row fade, and so do the people and doors nothing points at."
      ],
      "changes": ["~ 2 of 4 permissions kept", "− 4 key links"],
      "scene": {
        "show": ["db", "people", "doors", "permissions", "work", "out", "access", "client", "screen"],
        "rows": { "access": [] },
        "state": {
          "permissions.g1": "dim", "permissions.g2": "picked", "permissions.g3": "dim", "permissions.g4": "picked",
          "people.p1": "picked", "people.p2": "dim", "people.p3": "picked", "people.p4": "dim",
          "doors.d1": "dim", "doors.d2": "picked", "doors.d3": "dim"
        },
        "apps": { "screen": { "state": "loading", "chip": "Lab A" } },
        "links": [
          { "from": "permissions.g2", "to": "people.p1", "kind": "key" },
          { "from": "permissions.g4", "to": "people.p3", "kind": "key" },
          { "from": "permissions.g2", "to": "doors.d2", "kind": "key" },
          { "from": "permissions.g4", "to": "doors.d2", "kind": "key" }
        ],
        "bubbles": [{ "at": "permissions", "text": "2 of 4 rows kept", "tone": "info" }],
        "code": { "lines": [6], "phases": ["from", "join", "where"] }
      }
    },
    {
      "short": "Result",
      "chapter": "solution",
      "title": "Three rows make one result row",
      "body": [
        "<code>SELECT</code> picks the columns to send back. Each kept permission becomes one result row: the name from its person, the door name from its door, the end date from itself.",
        "So each result row is built from <b>3 rows</b>, one per table. Two permissions were kept, so the result holds 2 rows. Ada's end date is NULL: none was set."
      ],
      "changes": ["+ 2 result rows", "~ Result: 0 → 2 rows"],
      "scene": {
        "show": ["db", "people", "doors", "permissions", "work", "out", "access", "client", "screen"],
        "state": {
          "permissions.g1": "dim", "permissions.g2": "picked", "permissions.g3": "dim", "permissions.g4": "picked",
          "people.p1": "picked", "people.p2": "dim", "people.p3": "picked", "people.p4": "dim",
          "doors.d1": "dim", "doors.d2": "picked", "doors.d3": "dim",
          "access.r1": "new", "access.r2": "new"
        },
        "apps": { "screen": { "state": "loading", "chip": "Lab A" } },
        "links": [
          { "from": "permissions.g2", "to": "people.p1", "kind": "key" },
          { "from": "permissions.g4", "to": "people.p3", "kind": "key" },
          { "from": "permissions.g2", "to": "doors.d2", "kind": "key" },
          { "from": "permissions.g4", "to": "doors.d2", "kind": "key" },
          { "from": "permissions.g2", "to": "access.r1", "kind": "scan" },
          { "from": "permissions.g4", "to": "access.r2", "kind": "scan" }
        ],
        "bubbles": [{ "at": "access", "text": "2 rows", "tone": "ok" }],
        "code": { "lines": [1, 2], "phases": ["from", "join", "where", "select"] }
      }
    },
    {
      "short": "Cards",
      "chapter": "solution",
      "title": "Two rows, two cards",
      "body": [
        "The result travels back to the screen. The screen knows nothing about tables or keys. It draws one card for each row it receives, in the order they arrive.",
        "Watch each row feed its card: <b>2 rows, 2 cards</b>, and the count under the list says 2. Mina sees Ada and Chloe, and when Chloe's access ends."
      ],
      "changes": ["+ 2 cards on the screen", "~ People with access: 2"],
      "scene": {
        "show": ["db", "people", "doors", "permissions", "work", "out", "access", "client", "screen"],
        "state": {
          "permissions.g1": "dim", "permissions.g2": "picked", "permissions.g3": "dim", "permissions.g4": "picked",
          "people.p1": "picked", "people.p2": "dim", "people.p3": "picked", "people.p4": "dim",
          "doors.d1": "dim", "doors.d2": "picked", "doors.d3": "dim"
        },
        "apps": { "screen": { "state": "filled", "chip": "Lab A", "sub": "Lab A · 2 people", "items": ["i1", "i2"], "footer": "2" } },
        "links": [
          { "from": "access.r1", "to": "screen.i1", "kind": "feed", "dot": true },
          { "from": "access.r2", "to": "screen.i2", "kind": "feed", "dot": true }
        ],
        "bubbles": [{ "at": "screen", "text": "2 rows → 2 cards", "tone": "ok" }],
        "code": { "phases": ["from", "join", "where", "select"] }
      }
    },
    {
      "short": "One less",
      "chapter": "insight",
      "title": "Case: Chloe's permission is deleted",
      "body": [
        "Mina removes Chloe's lab permission. One <code>DELETE</code> takes row 4 out of <b>permissions</b>. Chloe is still in people, and Lab A is still in doors.",
        "The screen asks its query again. With only 2 of her 3 rows left, Chloe makes no result row: <b>1 row, 1 card</b>. Putting one name on the screen takes all three."
      ],
      "callout": { "kind": "insight", "text": "The screen stores no names. It shows whatever the three tables say at the moment it asks." },
      "changes": ["− Permission row 4", "− Chloe's result row", "~ Cards: 2 → 1"],
      "scene": {
        "show": ["db", "people", "doors", "permissions", "work", "out", "access", "client", "screen"],
        "state": {
          "permissions.g1": "dim", "permissions.g2": "picked", "permissions.g3": "dim", "permissions.g4": "gone",
          "people.p1": "picked", "people.p2": "dim", "people.p3": "dim", "people.p4": "dim",
          "doors.d1": "dim", "doors.d2": "picked", "doors.d3": "dim",
          "access.r2": "gone"
        },
        "apps": { "screen": { "state": "filled", "chip": "Lab A", "sub": "Lab A · 1 person", "items": ["i1"], "footer": "1" } },
        "notes": { "work": { "lines": [{ "label": "rows read", "value": "3" }, { "label": "key lookups", "value": "6" }] } },
        "links": [{ "from": "access.r1", "to": "screen.i1", "kind": "feed", "dot": true }],
        "bubbles": [
          { "at": "permissions", "text": "1 row deleted", "tone": "warn" },
          { "at": "screen", "text": "1 row → 1 card", "tone": "ok" }
        ],
        "code": { "text": ["DELETE FROM permissions", "WHERE id = 4;"], "lines": [1, 2] }
      }
    }
  ]
});
