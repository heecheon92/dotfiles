Diorama.walkthrough({
  "id": "coffee-shop-wifi",
  "title": "A Password on Café Wi-Fi",
  "question": "Who can read your password on café Wi-Fi?",
  "summary": "Follow one password from a café table to the bank, and count how much of it a stranger can read.",
  "minutes": 7,
  "level": "beginner",
  "note": "A simplified picture of HTTPS on open Wi-Fi. The people and the message counts are made up.",
  "sources": [
    { "claim": "One visit to the bank is 2 messages: the login going out and the balance coming back.", "kind": "assumption", "source": "Simplified for this example; a real page load is many more messages." },
    { "claim": "An open Wi-Fi network does not scramble what it carries, so anyone in range can copy and read it.", "kind": "assumption", "source": "General knowledge about open Wi-Fi, not checked against a document for this example." },
    { "claim": "Each side sends a key share in the open and both work out the same key, which someone who only listens cannot.", "kind": "data", "source": "RFC 8446 (TLS 1.3), sections 1 and 2", "url": "https://www.rfc-editor.org/rfc/rfc8446" },
    { "claim": "The server proves who it is with a certificate, and what is sent after that is visible only to the two ends.", "kind": "data", "source": "RFC 8446 (TLS 1.3), section 1", "url": "https://www.rfc-editor.org/rfc/rfc8446" },
    { "claim": "Ana, Eve, the café and bank.example are invented.", "kind": "assumption", "source": "The story of this example." }
  ],
  "goals": [
    { "text": "Why open Wi-Fi lets a stranger read along", "step": 2 },
    { "text": "How two sides agree on a key in public", "step": 3 },
    { "text": "What a certificate proves", "step": 4 },
    { "text": "What still reaches the stranger, and in what form", "step": 5 },
    { "text": "Why a certificate warning matters", "step": 6 }
  ],
  "metrics": [
    { "id": "read", "label": "Eve reads", "unit": "msgs", "icon": "search" },
    { "id": "hidden", "label": "Hidden", "unit": "msgs", "icon": "lock" },
    { "id": "total", "label": "Sent", "unit": "msgs", "icon": "mail" }
  ],
  "legend": [
    { "kind": "request", "label": "message" },
    { "kind": "response", "label": "reply" },
    { "kind": "key", "label": "key share" },
    { "kind": "file", "label": "certificate" },
    { "kind": "sealed", "label": "sealed message" },
    { "kind": "poison", "label": "fake page" }
  ],
  "nodes": {
    "ana": { "type": "actor", "look": "figure", "x": 0, "y": 0, "color": "green", "label": "Ana", "sub": "at her table" },
    "router": { "type": "block", "x": 0, "y": 9, "color": "yellow", "glyph": "wifi", "label": "Café Wi-Fi", "sub": "open network" },
    "bank": { "type": "building", "form": "bank", "x": 0, "y": 20, "color": "orange", "label": "bank.example" },
    "login": { "type": "block", "x": -9, "y": 20, "color": "orange", "glyph": "gear", "label": "Login check", "sub": "inside the bank" },
    "eve": { "type": "actor", "look": "attacker", "x": 9, "y": 9, "color": "violet", "label": "Eve", "sub": "two tables away" },
    "twin": { "type": "actor", "look": "robot", "x": 9, "y": 0, "color": "violet", "label": "Fake hotspot", "sub": "run by Eve" }
  },
  "links": {
    "air": { "from": "ana", "to": "router", "label": "radio" },
    "wan": { "from": "router", "to": "bank", "label": "internet" },
    "check": { "from": "bank", "to": "login", "label": "check" },
    "sniff": { "from": "router", "to": "eve", "label": "copy", "badge": "search" },
    "fake": { "from": "twin", "to": "ana", "label": "her hotspot" }
  },
  "steps": [
    {
      "short": "Join",
      "chapter": "setup",
      "title": "Ana joins the café Wi-Fi",
      "body": [
        "Ana opens her laptop in a café and joins its free Wi-Fi. The <span class=\"term\">router</span> on the wall sends and receives everything as radio.",
        "She wants to check her balance at <code>bank.example</code>. Follow her password from the table to the bank, and count who can read it on the way."
      ],
      "metrics": { "read": null, "hidden": null, "total": null },
      "scene": {
        "show": ["ana", "router"],
        "state": { "router": { "motion": "radio" } },
        "links": { "air": {} },
        "flows": [{ "route": ["air"], "kind": "request", "label": "join", "rate": 0.5 }],
        "panel": null
      }
    },
    {
      "short": "To bank",
      "chapter": "setup",
      "title": "Her password travels to the bank",
      "body": [
        "Ana types her password. It goes by radio to the router, over the internet to the bank, and a <span class=\"term\">login check</span> inside the bank compares it.",
        "The bank answers with her balance. One message goes out and one comes back, and each of them crosses the café as radio."
      ],
      "changes": ["+ Bank and its login check", "+ Password on its way"],
      "metrics": { "read": null, "hidden": null, "total": null },
      "scene": {
        "show": ["ana", "router", "bank", "login"],
        "state": { "router": { "motion": "blink" }, "login": { "motion": "spin" } },
        "links": { "air": {}, "wan": {}, "check": {} },
        "flows": [{ "route": ["air", "wan", "check"], "kind": "request", "label": "password", "bounce": true, "rate": 0.5 }],
        "panel": null
      }
    },
    {
      "short": "Overheard",
      "chapter": "problem",
      "title": "Eve hears every word",
      "body": [
        "Radio does not stop at Ana's table. <b>Eve</b>, two tables away, sets her laptop to listen and gets a copy of everything the router sends and receives.",
        "On open Wi-Fi nothing is scrambled, so Eve reads both messages: the password going out and the balance coming back. That is <b>2 of 2</b>."
      ],
      "callout": { "kind": "warn", "text": "Anyone in range can listen. Nobody has to break in, and Ana gets no sign that it happened." },
      "changes": ["+ Eve, listening", "~ Password read", "+ Readable: 2 of 2"],
      "metrics": { "read": 2, "hidden": 0, "total": 2 },
      "scene": {
        "show": ["ana", "router", "bank", "login", "eve"],
        "state": {
          "ana": { "hit": true, "tags": [{ "text": "password read", "tone": "red" }] },
          "router": { "motion": "ring" },
          "login": { "dim": true },
          "eve": { "tags": [{ "text": "reads 2 of 2", "tone": "red" }] }
        },
        "links": { "air": {}, "wan": {}, "check": { "style": "off", "label": "" }, "sniff": {} },
        "flows": [
          { "route": ["air", "wan"], "kind": "request", "label": "password", "bounce": true, "rate": 0.5 },
          { "route": ["sniff"], "kind": "request", "label": "password", "rate": 0.5 }
        ],
        "panel": null
      }
    },
    {
      "short": "Shared key",
      "chapter": "technique",
      "title": "Both sides make one key",
      "body": [
        "With HTTPS, Ana's browser and the bank first swap one <span class=\"term\">key share</span> each, in the open. Each side mixes the other's share with a secret it never sends.",
        "Both arrive at the same key. Eve copied both shares, but without one of the secrets she cannot work the key out."
      ],
      "callout": { "kind": "insight", "text": "The key itself never travels. Only two halves do, and they are useless on their own." },
      "changes": ["+ Key shares swapped", "~ Eve holds shares only"],
      "metrics": { "read": 2, "hidden": 0, "total": 2 },
      "scene": {
        "show": ["ana", "router", "bank", "login", "eve"],
        "state": {
          "login": { "dim": true },
          "eve": { "tags": [{ "text": "has both shares", "tone": "amber" }] }
        },
        "links": { "air": {}, "wan": {}, "check": { "style": "off", "label": "" }, "sniff": {} },
        "flows": [
          { "route": ["air", "wan"], "kind": "key", "label": "key share", "rate": 0.6 },
          { "route": ["~wan", "~air"], "kind": "key", "rate": 0.6 },
          { "route": ["sniff"], "kind": "key", "rate": 0.6 }
        ],
        "panel": null,
        "bubble": { "at": "ana", "text": "Her half of the secret stays on her laptop." }
      }
    },
    {
      "short": "Certificate",
      "chapter": "technique",
      "title": "The bank shows its certificate",
      "body": [
        "A key shared with a stranger is not enough: Ana must know the other end is the bank. The bank sends its <span class=\"term\">certificate</span>, a signed document naming <code>bank.example</code>.",
        "Her browser checks the name and the signature against a list it already trusts. Both match, so the padlock appears."
      ],
      "changes": ["+ Certificate checked", "+ Link marked as verified"],
      "metrics": { "read": 2, "hidden": 0, "total": 2 },
      "scene": {
        "show": ["ana", "router", "bank", "login", "eve"],
        "state": {
          "ana": { "tags": [{ "text": "name matches", "tone": "green" }] },
          "bank": { "motion": "glow" },
          "login": { "dim": true },
          "eve": { "dim": true }
        },
        "links": { "air": {}, "wan": { "badge": "shield" }, "check": { "style": "off", "label": "" }, "sniff": { "style": "off" } },
        "flows": [{ "route": ["~wan", "~air"], "kind": "file", "label": "certificate", "rate": 0.6 }],
        "panel": null
      }
    },
    {
      "short": "Sealed",
      "chapter": "solution",
      "title": "The same login travels sealed",
      "body": [
        "Ana logs in again. This time every message is locked with the shared key before it leaves her laptop, and only the bank can open it.",
        "Eve still gets her copies, but they are scrambled bytes. She reads <b>0 of 2</b>; the other 2 pass her sealed."
      ],
      "changes": ["~ Messages sealed", "~ Readable: 0 of 2"],
      "metrics": { "read": 0, "hidden": 2, "total": 2 },
      "scene": {
        "show": ["ana", "router", "bank", "login", "eve"],
        "state": {
          "ana": { "tags": [{ "text": "padlock on", "tone": "green", "icon": "lock" }] },
          "eve": { "tags": [{ "text": "reads 0 of 2", "tone": "green" }] }
        },
        "links": { "air": { "style": "tunnel" }, "wan": { "style": "tunnel", "badge": "lock" }, "check": {}, "sniff": {} },
        "flows": [
          { "route": ["air", "wan", "check"], "kind": "sealed", "label": "password", "bounce": true, "rate": 0.5 },
          { "route": ["sniff"], "kind": "sealed", "rate": 0.5 }
        ],
        "panel": null
      }
    },
    {
      "short": "Fake hotspot",
      "chapter": "tradeoff",
      "title": "A fake hotspot gets caught",
      "body": [
        "Eve tries harder. She starts a hotspot of her own with the café's name. If Ana joins it, Eve stands in the middle and hands her a <b>fake login page</b>.",
        "The page cannot carry the bank's certificate, so the check from step 5 fails and the browser shows a warning. HTTPS holds only if Ana stops there."
      ],
      "callout": { "kind": "warn", "text": "A certificate warning on a familiar site means someone may be in the middle. Close the page; do not click through." },
      "changes": ["+ Fake hotspot", "+ Fake page refused"],
      "metrics": { "read": 0, "hidden": 2, "total": 2 },
      "scene": {
        "show": ["ana", "router", "bank", "login", "eve", "twin"],
        "state": {
          "ana": { "hit": true, "motion": "alarm", "tags": [{ "text": "warning shown", "tone": "red", "icon": "alert" }] },
          "router": { "dim": true },
          "bank": { "dim": true },
          "login": { "dim": true },
          "twin": { "motion": "float", "tags": [{ "text": "same name", "tone": "amber" }] }
        },
        "links": { "air": { "style": "off", "label": "" }, "wan": { "style": "off", "label": "" }, "check": { "style": "off", "label": "" }, "fake": { "style": "infected" } },
        "flows": [{ "route": ["fake"], "kind": "poison", "label": "fake page", "rate": 0.5, "fail": 1 }],
        "panel": null
      }
    },
    {
      "short": "Recap",
      "chapter": "recap",
      "title": "What the café can and cannot see",
      "body": [
        "On open Wi-Fi Eve read <b>2 of 2</b> messages. With HTTPS she reads <b>0 of 2</b>, and a fake hotspot works only if a warning is ignored.",
        "<ul class=\"takeaways\"><li><b>Radio</b> reaches everyone in range, wanted or not.</li><li><b>Key shares</b> travel in the open; the key never does.</li><li>The <b>certificate</b> proves who holds the other end.</li><li>A <b>warning</b> is the protection working. Stop there.</li></ul>"
      ],
      "callout": { "kind": "next", "text": "What Eve still sees: which site Ana talks to, how much and when. That is the next thing to hide." },
      "metrics": { "read": 0, "hidden": 2, "total": 2 },
      "scene": {
        "show": ["ana", "router", "bank", "login", "eve"],
        "state": { "eve": { "dim": true } },
        "links": { "air": { "style": "tunnel" }, "wan": { "style": "tunnel", "badge": "lock" }, "check": {}, "sniff": { "style": "off" } },
        "flows": [{ "route": ["air", "wan", "check"], "kind": "sealed", "bounce": true, "rate": 0.5 }],
        "panel": {
          "title": "One visit to the bank",
          "lines": ["Open Wi-Fi   read 2, hidden 0", "With HTTPS   read 0, hidden 2", "= Eve reads 0 of 2 messages"]
        }
      }
    }
  ]
});
