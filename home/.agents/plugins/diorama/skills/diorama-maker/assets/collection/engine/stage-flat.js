/*
 * Diorama flat stage ("flat"): a flat board on a faint grid for data that moves through tables,
 * an app screen and notes. It draws zones, table cards with rows and key chips, an app window
 * with item cards, dashed notes, links between rows and cards, and bubbles pinned above a node;
 * the reader pans and zooms it. A scene says which rows each table holds, each row's state, the
 * links, the app's state and the bubbles. The board itself never moves between scenes.
 *
 * The shell (engine/diorama.js) loads this file for a template that names the stage. The
 * contract is described in the diorama-maker skill: references/templates.md.
 */
Diorama.defineStage('flat', (kit) => {
  'use strict';

  const { esc, clamp, lerp, n1, n2, inOut, outCubic, isObject, GLYPH, FALLBACK_GLYPH, iconHtml, lifetime } = kit;
  const motionQuery = kit.motion;
  const phoneQuery = matchMedia('(max-width: 600px)');

  /* ================= Constants ================= */

  const G = 20;                          // one grid unit, in board px
  const REF = { W: 960, H: 540 };        // the reference stage size the checks and the stills use
  const COLORS = ['blue', 'orange', 'yellow', 'green', 'violet', 'gray'];
  const ROW_STATES = ['picked', 'dim', 'new', 'gone'];
  const LINK_KINDS = ['key', 'feed', 'scan'];
  const BUBBLE_TONES = { ok: ['green', 'check'], warn: ['amber', 'alert'], info: ['blue', 'info'] };
  const APP_STATES = ['loading', 'empty', 'filled'];
  const KEY_HUES = 8;                    // chip colours before they repeat
  const TYPES = ['zone', 'table', 'app', 'note'];

  // Sizes of the drawings, in board px.
  const T = { pad: 10, head: 42, colH: 22, rowH: 26, gap: 5, foot: 10, cellPad: 9, colGap: 16, chipPad: 7 };
  const A = { bar: 30, pad: 12, head: 50, chips: 28, itemH: 40, gap: 6, foot: 34, bottom: 12 };
  const N = { pad: 10, head: 20, line: 17 };
  const B = { h: 26, gap: 11, size: 11 };
  const SMALLEST = 9.5;                  // the smallest text the board draws

  // Icons the board and its controls use besides the shell's.
  const FLAT_GLYPH = {
    table: '<rect x="4" y="5" width="16" height="14" rx="2"/><path d="M4 10h16M4 14.5h16M10 10v9"/>',
    rows: '<rect x="4" y="5" width="16" height="14" rx="2"/><path d="M4 9.7h16M4 14.3h16"/>',
    screen: '<rect x="3.5" y="5" width="17" height="14" rx="2"/><path d="M3.5 9h17M6.5 7h.01M9 7h.01"/>',
  };
  const UI_GLYPH = {
    'zoom-in': '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.4 15.4 5 5M7.7 10.5h5.6M10.5 7.7v5.6"/>',
    'zoom-out': '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.4 15.4 5 5M7.7 10.5h5.6"/>',
    fit: '<path d="M4 9V5.5C4 4.7 4.7 4 5.5 4H9M15 4h3.5c.8 0 1.5.7 1.5 1.5V9M20 15v3.5c0 .8-.7 1.5-1.5 1.5H15M9 20H5.5C4.7 20 4 19.3 4 18.5V15"/>',
  };
  const glyphOf = (name) => FLAT_GLYPH[name] || GLYPH[name] || FALLBACK_GLYPH;
  const knownGlyph = (name) => typeof name === 'string' && (Object.hasOwn(FLAT_GLYPH, name) || Object.hasOwn(GLYPH, name));
  const glyph = (name, cx, cy, size = 14, sw = 2) => `<g class="fl-gl" transform="translate(${n1(cx - size / 2)} ${n1(cy - size / 2)}) scale(${n2(size / 24)})" stroke-width="${sw}">${glyphOf(name)}</g>`;

  // Text widths for layout come from a canvas using the same font stack as the SVG text.
  let measureCtx = null, MONO = 'monospace';
  const widthCache = new Map();
  function textW(text, size, weight = 600) {
    const key = `${weight}|${size}|${text}`;
    let w = widthCache.get(key);
    if (w === undefined) {
      if (!measureCtx) {
        measureCtx = document.createElement('canvas').getContext('2d');
        MONO = getComputedStyle(document.documentElement).getPropertyValue('--mono').trim() || 'monospace';
      }
      measureCtx.font = `${weight} ${size}px ${MONO}`;
      w = measureCtx.measureText(String(text)).width;
      widthCache.set(key, w);
    }
    return w;
  }
  // Text cut to a width, with an ellipsis when it does not fit.
  function fitText(text, size, weight, max) {
    let s = String(text);
    if (textW(s, size, weight) <= max) return s;
    while (s.length > 1 && textW(`${s}…`, size, weight) > max) s = s.slice(0, -1);
    return `${s.trimEnd()}…`;
  }

  const isNum = (v) => typeof v === 'number' && Number.isFinite(v);
  const q = (s) => JSON.stringify(String(s ?? ''));
  const str = (v, d = '') => (typeof v === 'string' ? v : d);
  const overlap = (a, b, m = 0) => a.x < b.x + b.w + m && b.x < a.x + a.w + m && a.y < b.y + b.h + m && b.y < a.y + a.h + m;
  const inside = (a, z) => a.x >= z.x && a.y >= z.y && a.x + a.w <= z.x + z.w && a.y + a.h <= z.y + z.h;

  /* ================= Contract: data check and page parts ================= */

  // Why the data cannot be drawn at all, or null; smaller mistakes are reported by model().
  function unusable(data) {
    if (!isObject(data.nodes) || !Object.keys(data.nodes).length) return 'it has nothing to draw: give it "tables" (and "zones", "apps" or "notes")';
    return null;
  }

  // The stage's markup in three pieces that a template places in its page: the camera, replay and
  // pause buttons; the board with its scroll hint; the board's text alternative. mount() finds
  // them again by their data-fl attributes.
  function parts(opts = {}) {
    return {
      controls: `<div class="fl-cam" role="group" aria-label="Camera">
          <button data-fl="zoomOutBtn" class="btn small icon" type="button" aria-label="Zoom out" aria-keyshortcuts="-" title="Zoom out (-)">${iconHtml('zoom-out', UI_GLYPH)}</button>
          <button data-fl="zoomInBtn" class="btn small icon" type="button" aria-label="Zoom in" aria-keyshortcuts="+" title="Zoom in (+)">${iconHtml('zoom-in', UI_GLYPH)}</button>
          <button data-fl="fitBtn" class="btn small icon" type="button" aria-label="Fit the board" aria-keyshortcuts="F" title="Fit the board (F)">${iconHtml('fit', UI_GLYPH)}</button>
        </div>
        <button data-fl="replayBtn" class="btn small" type="button" title="${esc(opts.replayTitle || 'Replay (R)')}"></button>
        <button data-fl="pauseBtn" class="btn small" type="button" aria-pressed="false" title="Pause or resume (Space)"></button>`,
      scene: `<div data-fl="wrap" class="fl-wrap">
        <svg data-fl="scene" class="fl-scene fl-st" role="group" aria-labelledby="fl-scene-title" aria-describedby="fl-scene-text">
          <title id="fl-scene-title" data-fl="title">Board</title>
          <defs>${defsMarkup()}</defs>
          ${floorSvg()}
          <g data-fl="layerOld" aria-hidden="true"></g>
          <g data-fl="layer" aria-hidden="true"></g>
          <g data-fl="layerDots" class="fl-dots" aria-hidden="true"></g>
        </svg>
      </div>
      <p data-fl="scrollHint" class="fl-hint" hidden>Swipe sideways to see the whole board.</p>`,
      text: '<div id="fl-scene-text" data-fl="text" class="sr-only"></div>',
    };
  }

  // The grid of the floor: fine lines every unit, a stronger one every five.
  function defsMarkup() {
    return `<pattern id="fl-grid" width="${G}" height="${G}" patternUnits="userSpaceOnUse"><path class="fl-grid-l" d="M${G} 0H0V${G}"/></pattern>`
      + `<pattern id="fl-grid-5" width="${G * 5}" height="${G * 5}" patternUnits="userSpaceOnUse"><path class="fl-grid-l fl-grid-5" d="M${G * 5} 0H0V${G * 5}"/></pattern>`;
  }
  const floorSvg = () => '<g class="fl-floor" aria-hidden="true"><rect x="-6000" y="-6000" width="12000" height="12000" fill="url(#fl-grid)"/><rect x="-6000" y="-6000" width="12000" height="12000" fill="url(#fl-grid-5)"/></g>';

  /* ================= Model: the board and its scenes, read once ================= */

  const internals = new WeakMap();

  function buildModel(data) {
    const shapes = [];
    const bad = (m) => shapes.push(m);
    const RAW = Array.isArray(data.scenes) ? data.scenes : [];

    /* ---------- Nodes ---------- */
    // Each node keeps a fixed place: x, y is its top left corner in grid units.

    const NODES = new Map();
    for (const [id, raw] of Object.entries(isObject(data.nodes) ? data.nodes : {})) {
      const where = `${isObject(raw) && TYPES.includes(raw.type) ? raw.type : 'node'} ${q(id)}`;
      if (!isObject(raw) || !TYPES.includes(raw.type)) { bad(`${where} is not an object with a known type, so it is left out`); continue; }
      if (id.includes('.')) { bad(`${where}: an id may not contain ".", so it is left out`); continue; }
      const n = { id, type: raw.type, label: str(raw.label, id) };
      for (const k of ['x', 'y']) {
        if (!isNum(raw[k])) bad(`${where}: "${k}" is not a number, so 0 is used`);
        n[k] = (isNum(raw[k]) ? raw[k] : 0) * G;
      }
      if (raw.color !== undefined && !COLORS.includes(raw.color)) bad(`${where}: color ${q(raw.color)} is not one of ${COLORS.join(', ')}, so gray is used`);
      n.color = COLORS.includes(raw.color) ? raw.color : 'gray';
      if (raw.type === 'zone') {
        for (const k of ['w', 'h']) {
          if (!isNum(raw[k]) || raw[k] <= 0) bad(`${where}: "${k}" is not a positive number, so 10 is used`);
          n[k] = (isNum(raw[k]) && raw[k] > 0 ? raw[k] : 10) * G;
        }
      } else if (raw.type === 'table') readTable(n, raw, where);
      else if (raw.type === 'app') readApp(n, raw, where);
      else readNote(n, raw, where);
      NODES.set(id, n);
    }

    function readTable(n, raw, where) {
      if (raw.glyph !== undefined && !knownGlyph(raw.glyph)) bad(`${where}: glyph ${q(raw.glyph)} is not a glyph name, so the table glyph is used`);
      n.glyph = knownGlyph(raw.glyph) ? raw.glyph : 'table';
      n.unit = str(raw.unit, 'row');
      n.empty = str(raw.empty, 'no rows yet');
      n.minW = isNum(raw.w) ? raw.w * G : 0;
      n.columns = [];
      if (!Array.isArray(raw.columns) || !raw.columns.length) bad(`${where}: "columns" is not a list with at least one column`);
      for (const [k, c] of (Array.isArray(raw.columns) ? raw.columns : []).entries()) {
        const col = typeof c === 'string' ? { id: c } : c;
        if (!isObject(col) || typeof col.id !== 'string') { bad(`${where}: column ${k + 1} is not an object with an "id", so it is left out`); continue; }
        n.columns.push({ id: col.id, label: str(col.label, col.id), key: typeof col.key === 'string' && col.key ? col.key : null, from: typeof col.from === 'string' ? col.from : null });
      }
      n.rows = new Map();
      if (raw.rows !== undefined && !isObject(raw.rows)) bad(`${where}: "rows" is not an object of row id → values, so the table has no rows`);
      for (const [rid, r] of Object.entries(isObject(raw.rows) ? raw.rows : {})) {
        if (!isObject(r)) { bad(`${where}: row ${q(rid)} is not an object, so it is left out`); continue; }
        if (rid.includes('.')) { bad(`${where}: row id ${q(rid)} may not contain ".", so it is left out`); continue; }
        for (const k of Object.keys(r)) if (!n.columns.some((c) => c.id === k)) bad(`${where}: row ${q(rid)} has a value for ${q(k)}, which is not a column, so it is not shown`);
        n.rows.set(rid, r);
      }
    }

    function readApp(n, raw, where) {
      n.url = str(raw.url);
      n.heading = str(raw.heading, n.label);
      n.sub = str(raw.sub);
      n.chips = Array.isArray(raw.chips) ? raw.chips.filter((c) => typeof c === 'string') : [];
      n.footer = isObject(raw.footer) ? str(raw.footer.label) : str(raw.footer);
      n.emptyText = str(raw.empty, 'nothing loaded yet');
      n.w = (isNum(raw.w) && raw.w >= 10 ? raw.w : 16) * G;
      n.minH = isNum(raw.h) ? raw.h * G : 0;
      n.items = new Map();
      if (raw.items !== undefined && !isObject(raw.items)) bad(`${where}: "items" is not an object of item id → card, so the screen has no cards`);
      for (const [iid, it] of Object.entries(isObject(raw.items) ? raw.items : {})) {
        if (!isObject(it) || iid.includes('.')) { bad(`${where}: item ${q(iid)} is not an object with a plain id, so it is left out`); continue; }
        const title = str(it.title, iid);
        n.items.set(iid, { title, sub: str(it.sub), value: it.value == null ? '' : String(it.value), avatar: str(it.avatar, title.trim().charAt(0).toUpperCase()), color: COLORS.includes(it.color) ? it.color : n.color, row: typeof it.row === 'string' ? it.row : null });
      }
    }

    function noteLines(list, where) {
      if (!Array.isArray(list)) { bad(`${where}: "lines" is not a list, so the note is empty`); return []; }
      return list.filter((l, k) => (isObject(l) && typeof l.label === 'string') || (bad(`${where}: line ${k + 1} is not { label, value }, so it is left out`), false))
        .map((l) => ({ label: l.label, value: l.value == null ? '—' : String(l.value) }));
    }
    function readNote(n, raw, where) {
      n.lines = noteLines(raw.lines ?? [], where);
    }

    const byType = (type) => [...NODES.values()].filter((n) => n.type === type);
    const TABLES = byType('table');

    /* ---------- Key chips: one colour per value of a key, shared by every table ---------- */

    const hues = new Map();   // "<key>\u0000<value>" → hue index
    for (const t of TABLES) for (const c of t.columns) {
      if (!c.key) continue;
      for (const r of t.rows.values()) {
        const v = r[c.id];
        if (v == null) continue;
        const k = `${c.key}\u0000${v}`;
        if (!hues.has(k)) hues.set(k, hues.size);
      }
    }

    // One cell as the board and the result card show it.
    function cellOf(col, v) {
      if (v == null) return { kind: 'null', text: 'NULL' };
      if (col.key) return { kind: 'key', text: String(v), hue: hues.get(`${col.key}\u0000${v}`) % KEY_HUES };
      return { kind: 'text', text: String(v) };
    }
    const cellW = (c) => (c.kind === 'key' ? textW(c.text, 11.5, 800) + 2 * T.chipPad : c.kind === 'null' ? textW(c.text, 9.5, 800) + 14 : textW(c.text, 12, 600));

    /* ---------- Scenes ---------- */
    // A scene is read into a plan: what is shown, the rows of each table and their states, the
    // app's state and cards, the links with their geometry and the bubbles with their places.
    // Problems of form go to sceneShapes[k]; broken references and rules to found[k].

    const sceneShapes = RAW.map(() => []), found = RAW.map(() => []);
    const draft = RAW.map((entry, k) => readScene(isObject(entry) ? entry : {}, k));

    function readScene(entry, k) {
      const name = str(entry.name, `step ${k + 1}`);
      const sh = (field, what, end = 'so it is ignored') => sceneShapes[k].push(`${name}: scene.${field} ${what}, ${end}`);
      const miss = (m) => found[k].push(`${name}: ${m}`);
      const sc = isObject(entry.scene) ? entry.scene : {};
      if (entry.scene != null && !isObject(entry.scene)) sceneShapes[k].push(`${name}: "scene" is not an object, so the board is empty`);
      const listOf = (field) => {
        if (sc[field] == null) return [];
        if (!Array.isArray(sc[field])) { sh(field, 'is not a list'); return []; }
        return sc[field];
      };
      const mapOf = (field) => {
        if (sc[field] == null) return {};
        if (!isObject(sc[field])) { sh(field, 'is not an object'); return {}; }
        return sc[field];
      };

      const show = new Set();
      for (const id of listOf('show')) {
        if (!NODES.has(id)) miss(`scene.show names ${q(id)}, which is not a zone, table, app or note (rule 1)`);
        else show.add(id);
      }
      const shown = (type) => [...show].map((id) => NODES.get(id)).filter((n) => n.type === type);

      // Rows each shown table holds, in order: the scene's list, else every row of the table.
      const rows = new Map(), given = mapOf('rows');
      for (const id of Object.keys(given)) {
        const t = NODES.get(id);
        if (!t || t.type !== 'table') miss(`scene.rows names ${q(id)}, which is not a table (rule 1)`);
        else if (!show.has(id)) miss(`scene.rows lists rows for ${q(id)}, which this step does not show (rule 1)`);
      }
      for (const t of shown('table')) {
        let list = [...t.rows.keys()];
        if (given[t.id] !== undefined) {
          if (!Array.isArray(given[t.id])) sh(`rows.${t.id}`, 'is not a list of row ids', 'so every row is shown');
          else {
            list = [];
            for (const rid of given[t.id]) {
              if (!t.rows.has(rid)) miss(`scene.rows.${t.id} names row ${q(rid)}, which the table does not have (rule 1)`);
              else if (list.includes(rid)) miss(`scene.rows.${t.id} lists row ${q(rid)} twice (rule 1)`);
              else list.push(rid);
            }
          }
        }
        rows.set(t.id, list);
      }
      const hasRow = (ref) => {
        const [tid, rid] = splitRef(ref);
        return rows.has(tid) && rows.get(tid).includes(rid);
      };

      const state = new Map();
      for (const [ref, v] of Object.entries(mapOf('state'))) {
        if (!hasRow(ref)) miss(`scene.state names ${q(ref)}, which is not a row this step shows; write it as "<table>.<row>" (rule 1)`);
        else if (!ROW_STATES.includes(v)) sh(`state.${ref}`, `is ${q(v)}, not one of ${ROW_STATES.join(', ')}`);
        else state.set(ref, v);
      }

      const apps = new Map(), appsGiven = mapOf('apps');
      for (const id of Object.keys(appsGiven)) {
        const a = NODES.get(id);
        if (!a || a.type !== 'app') miss(`scene.apps names ${q(id)}, which is not an app (rule 1)`);
        else if (!show.has(id)) miss(`scene.apps sets ${q(id)}, which this step does not show (rule 1)`);
      }
      for (const a of shown('app')) {
        const g = isObject(appsGiven[a.id]) ? appsGiven[a.id] : {};
        if (appsGiven[a.id] != null && !isObject(appsGiven[a.id])) sh(`apps.${a.id}`, 'is not an object', 'so the screen is shown empty');
        if (g.state !== undefined && !APP_STATES.includes(g.state)) sh(`apps.${a.id}.state`, `is ${q(g.state)}, not one of ${APP_STATES.join(', ')}`, 'so the screen is shown empty');
        const items = [];
        if (g.items != null && !Array.isArray(g.items)) sh(`apps.${a.id}.items`, 'is not a list of item ids');
        for (const iid of Array.isArray(g.items) ? g.items : []) {
          if (!a.items.has(iid)) miss(`scene.apps.${a.id}.items names ${q(iid)}, which the app does not have (rule 1)`);
          else if (!items.includes(iid)) items.push(iid);
        }
        const st = APP_STATES.includes(g.state) ? g.state : 'empty';
        if (st === 'filled' && !items.length) miss(`the app ${q(a.id)} is "filled" but lists no items; give it items, or use "empty" (rule 5)`);
        if (st !== 'filled' && items.length) miss(`the app ${q(a.id)} is ${q(st)} but lists ${items.length} item${items.length === 1 ? '' : 's'}, which are not drawn; use "filled" (rule 5)`);
        for (const iid of st === 'filled' ? items : []) {
          const feed = a.items.get(iid).row;
          if (feed && !hasRow(feed)) miss(`the card ${q(`${a.id}.${iid}`)} is fed by the row ${q(feed)}, which this step does not show (rule 3)`);
        }
        const chip = typeof g.chip === 'string' ? g.chip : a.chips[0];
        if (typeof g.chip === 'string' && !a.chips.includes(g.chip)) miss(`scene.apps.${a.id}.chip ${q(g.chip)} is not one of the app's chips (rule 1)`);
        apps.set(a.id, { state: st, sub: typeof g.sub === 'string' ? g.sub : a.sub, chip, items: st === 'filled' ? items : [], footer: g.footer == null ? '' : String(g.footer) });
      }

      const notes = new Map(), notesGiven = mapOf('notes');
      for (const id of Object.keys(notesGiven)) {
        const n = NODES.get(id);
        if (!n || n.type !== 'note') miss(`scene.notes names ${q(id)}, which is not a note (rule 1)`);
        else if (!show.has(id)) miss(`scene.notes sets ${q(id)}, which this step does not show (rule 1)`);
      }
      for (const n of shown('note')) {
        const g = notesGiven[n.id];
        notes.set(n.id, isObject(g) && g.lines !== undefined ? noteLines(g.lines, `${name}: scene.notes.${n.id}`) : n.lines);
      }

      const links = [];
      for (const [i, l] of listOf('links').entries()) {
        if (!isObject(l) || typeof l.from !== 'string' || typeof l.to !== 'string') { sh(`links[${i}]`, 'is not { from, to, kind }', 'so it is left out'); continue; }
        if (l.kind !== undefined && !LINK_KINDS.includes(l.kind)) sh(`links[${i}].kind`, `is ${q(l.kind)}, not one of ${LINK_KINDS.join(', ')}`, 'so it is drawn as a key link');
        links.push({ from: l.from, to: l.to, kind: LINK_KINDS.includes(l.kind) ? l.kind : 'key', dot: l.dot === true });
      }

      const bubbles = [];
      for (const [i, b] of listOf('bubbles').entries()) {
        if (!isObject(b) || typeof b.at !== 'string' || typeof b.text !== 'string' || !b.text.trim()) { sh(`bubbles[${i}]`, 'is not { at, text } with some text', 'so it is left out'); continue; }
        if (b.tone !== undefined && !Object.hasOwn(BUBBLE_TONES, b.tone)) sh(`bubbles[${i}].tone`, `is ${q(b.tone)}, not one of ${Object.keys(BUBBLE_TONES).join(', ')}`, 'so "info" is used');
        const at = NODES.get(b.at);
        if (!at || at.type === 'zone') { miss(`a bubble is pinned to ${q(b.at)}, which is not a table, app or note (rule 1)`); continue; }
        if (!show.has(b.at)) { miss(`a bubble is pinned to ${q(b.at)}, which this step does not show (rule 2)`); continue; }
        if (bubbles.some((o) => o.at === b.at)) { miss(`${q(b.at)} has two bubbles; a node carries one (rule 6)`); continue; }
        bubbles.push({ at: b.at, text: b.text.trim(), tone: Object.hasOwn(BUBBLE_TONES, b.tone) ? b.tone : 'info' });
      }

      return { name, show, rows, state, apps, notes, links, bubbles, miss };
    }

    function splitRef(ref) {
      const k = String(ref).indexOf('.');
      return k < 0 ? [String(ref), null] : [ref.slice(0, k), ref.slice(k + 1)];
    }

    /* ---------- Geometry ---------- */
    // A table card is as tall as the most rows it ever holds, and an app window as the most cards,
    // so no card changes size from step to step.

    for (const t of TABLES) {
      const most = Math.max(1, ...draft.map((d) => (d.rows.get(t.id) || []).length));
      const widths = t.columns.map((c) => Math.max(textW(c.label.toUpperCase(), 9.5, 800) + c.label.length, ...[...t.rows.values()].map((r) => cellW(cellOf(c, r[c.id])))));
      const inner = widths.reduce((a, b) => a + b, 0) + T.colGap * Math.max(0, widths.length - 1) + 2 * T.cellPad;
      t.badgeW = textW(`${Math.max(most, t.rows.size)} ${t.unit}s`, 10.5, 700) + 16;
      const headW = 12 + 24 + 9 + textW(t.label, 13.5, 800) + 14 + t.badgeW + 12;
      t.w = Math.ceil(Math.max(inner + 2 * T.pad, headW, t.minW));
      const spare = (t.w - 2 * T.pad - inner) / Math.max(1, widths.length);
      let x = T.cellPad;
      t.cols = widths.map((cw) => { const at = x; x += cw + spare + T.colGap; return { x: at, w: cw + spare }; });
      t.most = most;
      t.h = T.head + T.colH + most * (T.rowH + T.gap) - T.gap + T.foot;
    }
    for (const a of byType('app')) {
      a.most = Math.max(2, ...draft.map((d) => (d.apps.get(a.id) || { items: [] }).items.length));
      a.listY = A.bar + A.head + (a.chips.length ? A.chips : 0);
      a.h = Math.max(a.minH, a.listY + a.most * (A.itemH + A.gap) - A.gap + (a.footer ? A.foot : 0) + A.bottom);
    }
    for (const n of byType('note')) {
      const all = [n.lines, ...draft.map((d) => d.notes.get(n.id) || [])];
      n.most = Math.max(1, ...all.map((l) => l.length));
      const lineW = (l) => textW(`${l.label} → `, 11, 600) + textW(l.value, 11, 800);
      n.w = Math.ceil(Math.max(textW(n.label.toUpperCase(), 9.5, 800) + n.label.length * 1.2, ...all.flat().map(lineW)) + 2 * N.pad);
      n.h = N.pad + N.head + n.most * N.line + N.pad - 4;
    }

    const rowRect = (t, i) => ({ x: t.x + T.pad, y: t.y + T.head + T.colH + i * (T.rowH + T.gap), w: t.w - 2 * T.pad, h: T.rowH });
    const itemRect = (a, i) => ({ x: a.x + A.pad, y: a.y + a.listY + i * (A.itemH + A.gap), w: a.w - 2 * A.pad, h: A.itemH });

    // Where a link end sits in scene d: a node, a row ("<table>.<row>") or a card ("<app>.<item>").
    function anchor(d, ref) {
      const [id, sub] = splitRef(ref), n = NODES.get(id);
      if (!n) return { err: `${q(ref)}, which does not exist (rule 1)` };
      if (!d.show.has(id)) return { err: `${q(ref)}, which this step does not show (rule 2)` };
      if (sub === null) return { rect: { x: n.x, y: n.y, w: n.w, h: n.h } };
      if (n.type === 'table') {
        if (!n.rows.has(sub)) return { err: `${q(ref)}, a row the table does not have (rule 1)` };
        const i = d.rows.get(id).indexOf(sub);
        return i < 0 ? { err: `${q(ref)}, a row this step does not show (rule 2)` } : { rect: rowRect(n, i) };
      }
      if (n.type === 'app') {
        if (!n.items.has(sub)) return { err: `${q(ref)}, a card the app does not have (rule 1)` };
        const i = d.apps.get(id).items.indexOf(sub);
        return i < 0 ? { err: `${q(ref)}, a card this step does not show (rule 2)` } : { rect: itemRect(n, i) };
      }
      return { err: `${q(ref)}: only a table has rows and only an app has cards (rule 1)` };
    }

    // A link leaves the side of `a` that faces `b` and arrives at the facing side of `b`, as one
    // curve with level ends. When one end sits above the other (a result row over the card it
    // feeds, two rows of one table), it goes round their right sides instead of through what
    // lies between them. `tip` is the point of the arrowhead.
    function linkGeom(a, b) {
      let p0, p3, d0, d1, reach;
      const my = (r) => r.y + r.h / 2;
      if (b.x >= a.x + a.w - 1) { p0 = [a.x + a.w + 2, my(a)]; p3 = [b.x - 2, my(b)]; d0 = d1 = [1, 0]; }
      else if (b.x + b.w <= a.x + 1) { p0 = [a.x - 2, my(a)]; p3 = [b.x + b.w + 2, my(b)]; d0 = d1 = [-1, 0]; }
      else {
        p0 = [a.x + a.w + 2, my(a)]; p3 = [b.x + b.w + 2, my(b)]; d0 = [1, 0]; d1 = [-1, 0];
        reach = clamp(Math.abs(p3[1] - p0[1]) * .35, 16, 44);
      }
      if (reach === undefined) reach = clamp(Math.hypot(p3[0] - p0[0], p3[1] - p0[1]) * .45, 18, 130);
      const end = [p3[0] - d1[0] * 6, p3[1] - d1[1] * 6];
      return { p0, c1: [p0[0] + d0[0] * reach, p0[1] + d0[1] * reach], c2: [end[0] - d1[0] * reach, end[1] - d1[1] * reach], p3: end, tip: p3, dir: d1 };
    }
    const curveAt = (g, t) => {
      const u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t;
      return [a * g.p0[0] + b * g.c1[0] + c * g.c2[0] + d * g.p3[0], a * g.p0[1] + b * g.c1[1] + c * g.c2[1] + d * g.p3[1]];
    };

    function bubbleRect(b) {
      const n = NODES.get(b.at), w = Math.ceil(textW(b.text, B.size, 700) + 40);
      return { x: Math.round(n.x + n.w / 2 - w / 2), y: n.y - B.h - B.gap, w, h: B.h };
    }

    const plans = draft.map((d) => {
      const links = [];
      for (const l of d.links) {
        const a = anchor(d, l.from), b = anchor(d, l.to);
        if (a.err || b.err) { d.miss(`a ${l.kind} link ${a.err ? 'starts at' : 'ends at'} ${a.err || b.err}`); continue; }
        links.push({ ...l, id: `${l.kind}:${l.from}>${l.to}`, geom: linkGeom(a.rect, b.rect) });
      }
      const order = [...NODES.values()].filter((n) => d.show.has(n.id));
      return {
        name: d.name, show: d.show, rows: d.rows, state: d.state, apps: d.apps, notes: d.notes, links,
        zones: order.filter((n) => n.type === 'zone'), cards: order.filter((n) => n.type !== 'zone'),
        bubbles: d.bubbles.map((b) => ({ ...b, rect: bubbleRect(b) })),
      };
    });

    /* ---------- Framing ---------- */
    // One camera for the whole walkthrough: everything any scene shows, so the board holds still.

    const everShown = [...NODES.values()].filter((n) => plans.some((p) => p.show.has(n.id)));
    const rects = everShown.map((n) => ({ x: n.x, y: n.y, w: n.w, h: n.h })).concat(plans.flatMap((p) => p.bubbles.map((b) => b.rect)));
    const BOUNDS = rects.length
      ? { x0: Math.min(...rects.map((r) => r.x)), y0: Math.min(...rects.map((r) => r.y)), x1: Math.max(...rects.map((r) => r.x + r.w)), y1: Math.max(...rects.map((r) => r.y + r.h)) }
      : { x0: 0, y0: 0, x1: 400, y1: 300 };

    // The view that shows the whole board in a W × H stage, leaving `inset` px free on each side.
    function fitView(W, H, inset = {}) {
      const m = 12, l = m + (inset.left || 0), r = m + (inset.right || 0), t = m + (inset.top || 0), b = m + (inset.bottom || 0);
      const bw = BOUNDS.x1 - BOUNDS.x0, bh = BOUNDS.y1 - BOUNDS.y0;
      const s = Math.max(.05, Math.min((W - l - r) / bw, (H - t - b) / bh, 1.25));
      return { s, x: BOUNDS.x0 - l / s - ((W - l - r) / s - bw) / 2, y: BOUNDS.y0 - t / s - ((H - t - b) / s - bh) / 2, w: W / s, h: H / s };
    }

    /* ---------- Checks ---------- */

    const nameOf = (n) => `the ${n.type} ${q(n.id)}`;
    // Node cards may not overlap each other or a bubble; a node sits wholly inside a zone or
    // wholly outside it, below the zone's title; bubbles keep clear of everything else.
    function layout(k) {
      const p = plans[k], hits = [];
      const cards = p.cards.map((n) => ({ n, r: { x: n.x, y: n.y, w: n.w, h: n.h } }));
      cards.forEach((a, i) => cards.slice(i + 1).forEach((b) => { if (overlap(a.r, b.r, 6)) hits.push(`${nameOf(a.n)} overlaps ${nameOf(b.n)}`); }));
      for (const z of p.zones) {
        const title = { x: z.x + 10, y: z.y + 4, w: textW(z.label.toUpperCase(), 10.5, 800) + z.label.length * 1.6 + 8, h: 20 };
        for (const c of cards) {
          if (overlap(c.r, z) && !inside(c.r, z)) hits.push(`${nameOf(c.n)} crosses the edge of the zone ${q(z.id)}`);
          else if (overlap(c.r, title)) hits.push(`${nameOf(c.n)} covers the title of the zone ${q(z.id)}`);
        }
        for (const b of p.bubbles) if (overlap(b.rect, title)) hits.push(`the bubble above ${q(b.at)} covers the title of the zone ${q(z.id)}`);
      }
      p.bubbles.forEach((b, i) => {
        for (const c of cards) if (overlap(b.rect, c.r, 2)) hits.push(`the bubble above ${q(b.at)} covers ${nameOf(c.n)}`);
        p.bubbles.slice(i + 1).forEach((o) => { if (overlap(b.rect, o.rect, 4)) hits.push(`the bubbles above ${q(b.at)} and ${q(o.at)} overlap`); });
      });
      return { overlaps: hits, smallest: p.show.size ? SMALLEST : Infinity, zoom: fitView(REF.W, REF.H).s };
    }

    // Problems that belong to no one scene.
    function wiring() {
      const out = [];
      for (const n of NODES.values()) {
        if (!everShown.includes(n)) out.push(`${nameOf(n)} is never shown; add it to a step's scene.show or remove it (rule 1)`);
        if (n.type === 'table') for (const c of n.columns) {
          if (c.from && !(NODES.get(c.from) && NODES.get(c.from).type === 'table')) out.push(`${nameOf(n)}: column ${q(c.id)} is "from" ${q(c.from)}, which is not a table (rule 1)`);
        }
        if (n.type === 'app') for (const [iid, it] of n.items) {
          if (!it.row) continue;
          const [tid, rid] = splitRef(it.row), t = NODES.get(tid);
          if (!t || t.type !== 'table' || !t.rows.has(rid)) out.push(`${nameOf(n)}: the card ${q(iid)} is fed by ${q(it.row)}, which is not a row of a table; write it as "<table>.<row>" (rule 1)`);
        }
      }
      return out;
    }
    const values = () => (hues.size > KEY_HUES ? [`the key columns hold ${hues.size} different values but there are ${KEY_HUES} chip colours, so colours repeat; show fewer keys (rule 7)`] : []);

    // What scene k shows, in a fixed form: equal strings mean the same picture.
    const signature = (k) => {
      const p = plans[k];
      return JSON.stringify([[...p.show], [...p.rows], [...p.state], [...p.apps], [...p.notes], p.links.map((l) => [l.id, l.dot]), p.bubbles.map((b) => [b.at, b.text, b.tone])]);
    };

    /* ---------- What a table holds in a scene (the board and the template's result card) ---------- */

    function tableAt(k, id) {
      const t = NODES.get(id), p = plans[k];
      if (!t || t.type !== 'table' || !p || !p.show.has(id)) return null;
      const ids = p.rows.get(id);
      return {
        label: t.label, unit: t.unit, color: t.color, count: ids.filter((rid) => p.state.get(`${id}.${rid}`) !== 'gone').length,
        columns: t.columns.map((c) => ({ id: c.id, label: c.label, key: !!c.key, from: c.from && NODES.get(c.from) ? NODES.get(c.from).color : null })),
        rows: ids.map((rid) => ({ id: rid, state: p.state.get(`${id}.${rid}`) || '', cells: t.columns.map((c) => cellOf(c, t.rows.get(rid)[c.id])) })),
      };
    }
    const countText = (n, unit) => `${n} ${unit}${n === 1 ? '' : 's'}`;

    /* ---------- Text alternative ---------- */

    const rowWords = (t, rid) => t.columns.map((c) => `${c.label} ${cellOf(c, t.rows.get(rid)[c.id]).text}`).join(', ');
    function refWords(ref) {
      const [id, sub] = splitRef(ref), n = NODES.get(id);
      if (sub === null) return `the ${n.type === 'app' ? 'screen' : n.type} ${n.label}`;
      if (n.type === 'table') return `the ${n.label} row with ${rowWords(n, sub)}`;
      return `the ${n.heading} card ${n.items.get(sub).title}`;
    }
    const STATE_WORDS = { picked: 'picked', dim: 'not involved', new: 'new', gone: 'removed' };
    const LINK_WORDS = { key: 'A key links', feed: 'A result row feeds: from', scan: 'Being read: from' };

    // One line of text per thing in scene k.
    function describe(k) {
      const p = plans[k], out = [];
      for (const z of p.zones) out.push(`Area: ${z.label}.`);
      for (const n of p.cards) {
        if (n.type === 'table') {
          const t = tableAt(k, n.id);
          const rows = t.rows.map((r) => `${rowWords(n, r.id)}${r.state ? ` (${STATE_WORDS[r.state]})` : ''}`);
          out.push(`Table ${n.label}, ${countText(t.count, n.unit)}${rows.length ? `: ${rows.join('; ')}` : ''}.`);
        } else if (n.type === 'app') {
          const a = p.apps.get(n.id);
          const cards = a.items.map((iid) => { const it = n.items.get(iid); return [it.title, it.sub, it.value].filter(Boolean).join(', '); });
          const what = a.state === 'loading' ? 'loading' : a.state === 'empty' ? n.emptyText : `${cards.length} card${cards.length === 1 ? '' : 's'}: ${cards.join('; ')}`;
          out.push(`Screen ${n.heading}${n.url ? ` at ${n.url}` : ''}${a.sub ? `, ${a.sub}` : ''}${n.chips.length ? `, filter ${a.chip}` : ''}: ${what}.${n.footer && a.footer ? ` ${n.footer} ${a.footer}.` : ''}`);
        } else out.push(`Note ${n.label}: ${p.notes.get(n.id).map((l) => `${l.label} ${l.value}`).join('; ')}.`);
      }
      for (const l of p.links) out.push(`${LINK_WORDS[l.kind]} ${refWords(l.from)} to ${refWords(l.to)}.`);
      for (const b of p.bubbles) out.push(`Above ${refWords(b.at)}: ${b.text}.`);
      return out;
    }

    /* ---------- Drawing ---------- */
    // One function draws a scene for the live board and for a still. `fx` (live only) says what
    // comes in and when: enter is a map of key → delay in ms, flash a set of row references.

    const at = (x, y) => `transform="translate(${n1(x)} ${n1(y)})"`;
    function inAttr(fx, key, cls, extra = '') {
      const d = fx ? fx.enter.get(key) : undefined;
      return `class="${cls}${d === undefined ? '' : ` fl-in${extra}`}"${d === undefined ? '' : ` style="--d:${Math.round(d)}ms"`}`;
    }

    function cellSvg(c, x, cy) {
      if (c.kind === 'key') {
        const w = textW(c.text, 11.5, 800) + 2 * T.chipPad;
        return `<rect class="fl-chip fl-k${c.hue}" x="${n1(x)}" y="${cy - 9}" width="${n1(w)}" height="18" rx="5"/><text class="fl-chip-t" x="${n1(x + w / 2)}" y="${cy + 4}" text-anchor="middle">${esc(c.text)}</text>`;
      }
      if (c.kind === 'null') {
        const w = textW(c.text, 9.5, 800) + 14;
        return `<rect class="fl-null" x="${n1(x)}" y="${cy - 8.5}" width="${n1(w)}" height="17" rx="5"/><text class="fl-null-t" x="${n1(x + w / 2)}" y="${cy + 3.4}" text-anchor="middle">${esc(c.text)}</text>`;
      }
      return `<text class="fl-cell" x="${n1(x)}" y="${cy + 4.2}">${esc(c.text)}</text>`;
    }

    function tableSvg(t, p, k, fx) {
      const data = tableAt(k, t.id), W = t.w, rw = W - 2 * T.pad;
      let s = `<g ${at(t.x, t.y)}><g ${inAttr(fx, `n:${t.id}`, `fl-node fl-table fl-c-${t.color}`)}>`;
      s += `<rect class="fl-drop" y="3" width="${W}" height="${t.h}" rx="12"/><rect class="fl-card" width="${W}" height="${t.h}" rx="12"/>`;
      s += `<rect class="fl-tile" x="12" y="10" width="24" height="22" rx="6"/>${glyph(t.glyph, 24, 21, 14)}`;
      s += `<text class="fl-name" x="45" y="26">${esc(t.label)}</text>`;
      s += `<g class="fl-count" data-table="${esc(t.id)}" data-n="${data.count}" data-unit="${esc(t.unit)}"><rect x="${n1(W - 12 - t.badgeW)}" y="12" width="${n1(t.badgeW)}" height="19" rx="9.5"/><text x="${n1(W - 12 - t.badgeW / 2)}" y="25.3" text-anchor="middle">${esc(countText(data.count, t.unit))}</text></g>`;
      s += `<path class="fl-rule" d="M0 ${T.head}H${W}"/>`;
      t.columns.forEach((c, i) => { s += `<text class="fl-col" x="${n1(T.pad + t.cols[i].x)}" y="${T.head + 15}">${esc(c.label.toUpperCase())}</text>`; });
      const top = T.head + T.colH;
      if (!data.rows.length) {
        s += `<rect class="fl-hollow" x="${T.pad}" y="${top}" width="${rw}" height="${t.h - top - T.foot}" rx="8"/><text class="fl-hollow-t" x="${W / 2}" y="${n1(top + (t.h - top - T.foot) / 2 + 4)}" text-anchor="middle">${esc(t.empty)}</text>`;
      }
      data.rows.forEach((r, i) => {
        const ref = `${t.id}.${r.id}`, cy = T.rowH / 2;
        s += `<g ${at(T.pad, top + i * (T.rowH + T.gap))}><g ${inAttr(fx, `r:${ref}`, `fl-row${r.state ? ` is-${r.state}` : ''}${fx && fx.flash.has(ref) ? ' fl-flash' : ''}`)} data-ref="${esc(ref)}">`;
        if (r.state === 'picked') s += `<rect class="fl-row-sh" y="2.5" width="${rw}" height="${T.rowH}" rx="7"/>`;
        s += `<rect class="fl-row-bg" width="${rw}" height="${T.rowH}" rx="7"/>`;
        t.columns.forEach((c, j) => {
          const from = c.from && NODES.get(c.from);
          if (from && !r.state) s += `<rect class="fl-band fl-c-${from.color}" x="${n1(t.cols[j].x - 5)}" y="3.5" width="${n1(t.cols[j].w + 10)}" height="${T.rowH - 7}" rx="4.5"/>`;
          s += cellSvg(r.cells[j], t.cols[j].x, cy);
        });
        if (r.state === 'gone') s += `<path class="fl-strike" d="M6 ${cy}H${rw - 6}"/>`;
        if (r.state === 'new') s += `<g class="fl-plus" ${at(rw - 1, 1)}><circle r="7"/><path d="M-3.2 0h6.4M0 -3.2v6.4"/></g>`;
        s += `<rect class="fl-row-fx" width="${rw}" height="${T.rowH}" rx="7"/></g></g>`;
      });
      return `${s}</g></g>`;
    }

    function appSvg(a, p, fx) {
      const st = p.apps.get(a.id), W = a.w, iw = W - 2 * A.pad;
      let s = `<g ${at(a.x, a.y)}><g ${inAttr(fx, `n:${a.id}`, `fl-node fl-app fl-c-${a.color}`)}>`;
      s += `<rect class="fl-drop" y="3" width="${W}" height="${a.h}" rx="12"/><rect class="fl-card" width="${W}" height="${a.h}" rx="12"/>`;
      s += `<circle class="fl-dot3 on" cx="16" cy="15" r="3.6"/><circle class="fl-dot3" cx="28" cy="15" r="3.6"/><circle class="fl-dot3" cx="40" cy="15" r="3.6"/>`;
      s += `<rect class="fl-url" x="54" y="6" width="${W - 66}" height="18" rx="6"/>${glyph('lock', 65, 15, 10, 2.4)}<text class="fl-url-t" x="74" y="18.8">${esc(fitText(a.url, 10.5, 600, W - 92))}</text>`;
      s += `<path class="fl-rule strong" d="M0 ${A.bar}H${W}"/>`;
      s += `<text class="fl-app-h" x="${A.pad + 2}" y="${A.bar + 24}">${esc(fitText(a.heading, 15, 800, iw - 4))}</text>`;
      s += `<g ${inAttr(fx, `a:${a.id}`, 'fl-app-body', ' fl-in-fade')}>`;
      s += `<text class="fl-app-s" x="${A.pad + 2}" y="${A.bar + 41}">${esc(fitText(st.state === 'loading' ? 'loading…' : st.sub, 11, 600, iw - 4))}</text>`;
      let cx = A.pad;
      for (const c of a.chips) {
        const w = textW(c, 10.5, 700) + 18;
        if (cx + w > W - A.pad) break;
        s += `<g class="fl-fchip${c === st.chip ? ' on' : ''}"><rect x="${n1(cx)}" y="${A.bar + A.head - 1}" width="${n1(w)}" height="20" rx="10"/><text x="${n1(cx + w / 2)}" y="${A.bar + A.head + 12.8}" text-anchor="middle">${esc(c)}</text></g>`;
        cx += w + 6;
      }
      const listH = a.most * (A.itemH + A.gap) - A.gap;
      if (st.state === 'empty') {
        s += `<rect class="fl-hollow" x="${A.pad}" y="${a.listY}" width="${iw}" height="${listH}" rx="9"/><text class="fl-hollow-t" x="${W / 2}" y="${n1(a.listY + listH / 2 + 4)}" text-anchor="middle">${esc(a.emptyText)}</text>`;
      } else if (st.state === 'loading') {
        for (let i = 0; i < a.most; i++) {
          const y = a.listY + i * (A.itemH + A.gap);
          s += `<g class="fl-skel" style="--i:${i}"><rect class="fl-hollow" x="${A.pad}" y="${y}" width="${iw}" height="${A.itemH}" rx="9"/><circle class="fl-skel-b" cx="${A.pad + 20}" cy="${y + 20}" r="10"/><rect class="fl-skel-b" x="${A.pad + 38}" y="${y + 12}" width="${n1(iw * .38)}" height="7" rx="3.5"/><rect class="fl-skel-b" x="${A.pad + 38}" y="${y + 24}" width="${n1(iw * .24)}" height="6" rx="3"/><rect class="fl-skel-b" x="${n1(A.pad + iw - 12 - iw * .16)}" y="${y + 16}" width="${n1(iw * .16)}" height="8" rx="4"/></g>`;
        }
      }
      st.items.forEach((iid, i) => {
        const it = a.items.get(iid), y = a.listY + i * (A.itemH + A.gap);
        const vw = it.value ? textW(it.value, 11.5, 800) : 0, tw = iw - 38 - 10 - (vw ? vw + 10 : 0);
        s += `<g ${at(A.pad, y)}><g ${inAttr(fx, `i:${a.id}.${iid}`, `fl-item fl-c-${it.color}`)} data-ref="${esc(`${a.id}.${iid}`)}">`;
        s += `<rect class="fl-item-sh" y="2.5" width="${iw}" height="${A.itemH}" rx="9"/><rect class="fl-item-bg" width="${iw}" height="${A.itemH}" rx="9"/>`;
        s += `<circle class="fl-ava" cx="20" cy="20" r="11"/><text class="fl-ava-t" x="20" y="24.2" text-anchor="middle">${esc(it.avatar)}</text>`;
        s += `<text class="fl-item-t" x="38" y="${it.sub ? 17.5 : 24}">${esc(fitText(it.title, 12, 800, tw))}</text>`;
        if (it.sub) s += `<text class="fl-item-s" x="38" y="31">${esc(fitText(it.sub, 10.5, 600, tw))}</text>`;
        if (it.value) s += `<text class="fl-item-v" x="${iw - 10}" y="24.2" text-anchor="end">${esc(it.value)}</text>`;
        s += '</g></g>';
      });
      if (a.footer) {
        const y = a.h - A.foot - 4;
        s += `<path class="fl-rule" d="M0 ${y}H${W}"/><text class="fl-foot-l" x="${A.pad + 2}" y="${y + 23}">${esc(a.footer)}</text><text class="fl-foot-v" x="${n1(A.pad + 2 + textW(a.footer, 11, 600) + 9)}" y="${y + 23}" data-foot="${esc(a.id)}">${esc(st.state === 'filled' ? st.footer : '—')}</text>`;
      }
      return `${s}</g></g></g>`;
    }

    function noteSvg(n, p, fx) {
      let s = `<g ${at(n.x, n.y)}><g ${inAttr(fx, `n:${n.id}`, 'fl-node fl-note')}><rect class="fl-note-bg" width="${n.w}" height="${n.h}" rx="10"/>`;
      s += `<text class="fl-col" x="${N.pad}" y="${N.pad + 9}">${esc(n.label.toUpperCase())}</text><g ${inAttr(fx, `v:${n.id}`, 'fl-note-lines', ' fl-in-fade')}>`;
      p.notes.get(n.id).forEach((l, i) => {
        const y = N.pad + N.head + i * N.line + 9;
        s += `<text class="fl-note-l" x="${N.pad}" y="${y}">${esc(l.label)} <tspan class="fl-note-a">→</tspan> <tspan class="fl-note-v">${esc(l.value)}</tspan></text>`;
      });
      return `${s}</g></g></g>`;
    }

    function linkSvg(l, i, fx) {
      const g = l.geom, d = `M${n1(g.p0[0])} ${n1(g.p0[1])}C${n1(g.c1[0])} ${n1(g.c1[1])} ${n1(g.c2[0])} ${n1(g.c2[1])} ${n1(g.p3[0])} ${n1(g.p3[1])}`;
      const [tx, ty] = g.tip, [dx, dy] = g.dir, bx = tx - dx * 7.5, by = ty - dy * 7.5;
      const head = `M${n1(tx)} ${n1(ty)}L${n1(bx - dy * 3.8)} ${n1(by + dx * 3.8)}L${n1(bx + dy * 3.8)} ${n1(by - dx * 3.8)}Z`;
      const entering = !!fx && fx.enter.has(`l:${l.id}`);
      // A link that comes in is drawn from its start: a mask along the same curve uncovers it,
      // whatever its dash pattern.
      const xs = [g.p0[0], g.c1[0], g.c2[0], g.tip[0]], ys = [g.p0[1], g.c1[1], g.c2[1], g.tip[1]];
      const mask = entering ? `<mask id="fl-m${i}" maskUnits="userSpaceOnUse" x="${n1(Math.min(...xs) - 12)}" y="${n1(Math.min(...ys) - 12)}" width="${n1(Math.max(...xs) - Math.min(...xs) + 24)}" height="${n1(Math.max(...ys) - Math.min(...ys) + 24)}"><path class="fl-draw" pathLength="1" d="${d}"/></mask>` : '';
      return `<g ${inAttr(fx, `l:${l.id}`, `fl-link fl-k-${l.kind}`)} data-link="${i}">${mask}<g${entering ? ` mask="url(#fl-m${i})"` : ''}><path class="fl-lk-case" d="${d}"/><path class="fl-lk" d="${d}"/></g>`
        + `<circle class="fl-lk-start" cx="${n1(g.p0[0])}" cy="${n1(g.p0[1])}" r="2.6"/><path class="fl-ah" d="${head}"/></g>`;
    }

    function bubbleSvg(b, fx) {
      const r = b.rect, [tone, icon] = BUBBLE_TONES[b.tone];
      return `<g ${at(r.x, r.y)}><g ${inAttr(fx, `b:${b.at}|${b.text}`, `fl-bubble tone-${tone}`, ' fl-in-drop')}>`
        + `<rect class="fl-drop" y="2.5" width="${r.w}" height="${r.h}" rx="13"/><path class="fl-bub-tail" d="M${r.w / 2 - 6} ${r.h - 1}L${r.w / 2} ${r.h + 6}L${r.w / 2 + 6} ${r.h - 1}"/>`
        + `<rect class="fl-bub-bg" width="${r.w}" height="${r.h}" rx="13"/><path class="fl-bub-join" d="M${r.w / 2 - 5} ${r.h - .6}H${r.w / 2 + 5}"/>`
        + `<g class="fl-bub-ic">${glyph(icon, 17, r.h / 2, 12, 2.4)}</g><text class="fl-bub-t" x="28" y="${r.h / 2 + 4}">${esc(b.text)}</text></g></g>`;
    }

    // Scene k as SVG: zones, cards, links and bubbles, back to front.
    function sceneSvg(k, fx = null) {
      const p = plans[k];
      if (!p) return '';
      let s = '';
      for (const z of p.zones) {
        s += `<g ${inAttr(fx, `n:${z.id}`, 'fl-zone', ' fl-in-fade')}><rect class="fl-zone-bg" x="${z.x}" y="${z.y}" width="${z.w}" height="${z.h}" rx="14"/><text class="fl-zone-t" x="${z.x + 14}" y="${z.y + 19}">${esc(z.label.toUpperCase())}</text></g>`;
      }
      for (const n of p.cards) s += n.type === 'table' ? tableSvg(n, p, k, fx) : n.type === 'app' ? appSvg(n, p, fx) : noteSvg(n, p, fx);
      p.links.forEach((l, i) => { s += linkSvg(l, i, fx); });
      for (const b of p.bubbles) s += bubbleSvg(b, fx);
      return s;
    }

    // Scene k settled, at the reference stage size or another { W, H }.
    function still(k, size = REF) {
      const v = fitView(size.W, size.H);
      return { viewBox: `${n1(v.x)} ${n1(v.y)} ${n1(v.w)} ${n1(v.h)}`, svg: floorSvg() + sceneSvg(k) };
    }

    const rules = (k) => found[k].slice();
    const model = {
      shapes, sceneShapes, reference: { W: REF.W, H: REF.H },
      wiring, values, rules, spacing: () => [], layout, signature,
      objects: (k) => plans[k].cards.map((n) => n.id),
      numbers: () => TABLES.length > 0,
      bubble: (k) => (plans[k].bubbles[0] ? { at: plans[k].bubbles[0].at, text: plans[k].bubbles[0].text } : null),
      bubbles: (k) => plans[k].bubbles.map((b) => ({ at: b.at, text: b.text, tone: b.tone })),
      flowLabels: () => [],
      kinds: (k) => [...new Set(plans[k].links.map((l) => l.kind))],
      table: tableAt,
      app: (k, id) => { const a = NODES.get(id), st = plans[k] && plans[k].apps.get(id); return a && st ? { heading: a.heading, state: st.state, items: st.items.length } : null; },
      has: (id, type) => NODES.has(id) && (!type || NODES.get(id).type === type),
      describe, still,
    };
    internals.set(model, { NODES, plans, BOUNDS, fitView, sceneSvg, curveAt, countText });
    return model;
  }

  /* ================= The live board ================= */

  function mount(host, model, opts = {}) {
    const M = internals.get(model);
    const { plans, BOUNDS } = M;
    const R = {};
    for (const el of host.querySelectorAll('[data-fl]')) R[el.dataset.fl] = el;
    const $ = (name) => R[name];
    const svg = $('scene'), wrap = $('wrap');
    const inset = opts.inset || {};
    let reduce = motionQuery.matches;

    // Everything asynchronous and every listener goes through life, so destroy() can cancel all of it.
    let alive = true;
    const life = lifetime();
    const nextFrame = life.frame, listen = life.listen;

    let cur = -1;          // the scene on the board (-1: none)
    let paused = false;
    let clock = 0;         // animation time in ms; stands still while paused
    const timers = [];     // { at, fn } on the stage clock
    let dots = [];         // { el, geom, from, period }
    let ticks = [];        // count badges counting to their new value
    const uiAnims = [];    // the reader's camera, on the page clock

    const after = (ms, fn) => { timers.push({ at: clock + ms, fn }); };

    /* ---------- Camera: the author's framing and the reader's view on top of it ---------- */

    let base = { s: 1, x: 0, y: 0, w: 800, h: 500 };
    const uv = { z: 1, px: 0, py: 0 };
    const FIT = { z: 1, px: 0, py: 0 };
    const ZOOM_MIN = .5, ZOOM_MAX = 4, ZOOM_STEP = 1.5;
    let viewAnim = null, viewGoal = null, camDirty = true, appShell = false, layoutMode = '';

    function applyCamera() {
      const w = base.w / uv.z, h = base.h / uv.z;
      const cx = base.x + base.w / 2 + uv.px, cy = base.y + base.h / 2 + uv.py;
      svg.setAttribute('viewBox', `${n2(cx - w / 2)} ${n2(cy - h / 2)} ${n2(w)} ${n2(h)}`);
      svg.classList.toggle('zoomed', uv.z > 1.001);
      const goal = viewGoal || uv;
      $('zoomInBtn').setAttribute('aria-disabled', String(goal.z >= ZOOM_MAX - 1e-6));
      $('zoomOutBtn').setAttribute('aria-disabled', String(goal.z <= ZOOM_MIN + 1e-6));
      camDirty = false;
    }
    function stopViewAnim() {
      const k = uiAnims.indexOf(viewAnim);
      if (k >= 0) uiAnims.splice(k, 1);
      viewAnim = viewGoal = null;
    }
    // Eases the reader's view on the page clock, so it also works while the board is paused.
    function animateView(to, dur) {
      stopViewAnim();
      if (reduce || dur <= 0) { Object.assign(uv, to); applyCamera(); return; }
      const from = { ...uv };
      let t0 = null;
      viewGoal = { ...to };
      viewAnim = (now) => {
        if (t0 === null) t0 = now;
        const u = Math.min(1, (now - t0) / dur), e = inOut(u);
        uv.z = lerp(from.z, to.z, e);
        uv.px = lerp(from.px, to.px, e);
        uv.py = lerp(from.py, to.py, e);
        camDirty = true;
        if (u < 1) return false;
        viewAnim = viewGoal = null;
        return true;
      };
      uiAnims.push(viewAnim);
    }
    function setView(to) {
      stopViewAnim();
      Object.assign(uv, to);
      applyCamera();
    }
    // Keeps the centre of the view over the board, so it can never be dragged out of sight.
    function clampView(v) {
      const z = clamp(v.z, ZOOM_MIN, ZOOM_MAX), cx = base.x + base.w / 2, cy = base.y + base.h / 2;
      return { z, px: clamp(cx + v.px, BOUNDS.x0, BOUNDS.x1) - cx, py: clamp(cy + v.py, BOUNDS.y0, BOUNDS.y1) - cy };
    }
    function boardPoint(x, y) {
      const m = svg.getScreenCTM(), vb = svg.viewBox.baseVal;
      if (!m || !vb || !vb.width) return null;
      const p = new DOMPoint(x, y).matrixTransform(m.inverse());
      return { wx: p.x, wy: p.y, fx: (p.x - vb.x) / vb.width, fy: (p.y - vb.y) / vb.height };
    }
    // The view at zoom z that shows board point (wx, wy) at place (fx, fy) of the stage.
    function viewKeeping(z, wx, wy, fx, fy) {
      z = clamp(z, ZOOM_MIN, ZOOM_MAX);
      const w = base.w / z, h = base.h / z;
      return clampView({ z, px: wx - (fx - .5) * w - (base.x + base.w / 2), py: wy - (fy - .5) * h - (base.y + base.h / 2) });
    }
    const sameView = (a, b) => Math.abs(a.z - b.z) < 1e-4 && Math.abs(a.px - b.px) < .01 && Math.abs(a.py - b.py) < .01;
    function zoomAt(factor, x, y) {
      const s = boardPoint(x, y);
      if (!s || cur < 0) return false;
      const to = viewKeeping(uv.z * factor, s.wx, s.wy, s.fx, s.fy);
      if (sameView(to, uv)) return false;
      setView(to);
      return true;
    }
    // Buttons and keys: one step in or out around the middle of what the reader sees.
    function zoomStep(dir) {
      if (cur < 0) return;
      const from = viewGoal || uv, w = wrap.getBoundingClientRect(), s = svg.getBoundingClientRect();
      const mid = s.width ? clamp((w.left + w.width / 2 - s.left) / s.width, 0, 1) : .5;
      let z = from.z * (dir > 0 ? ZOOM_STEP : 1 / ZOOM_STEP);
      // A step that would pass the author's framing stops on it, so 1× is always one of the stops.
      if ((from.z - 1) * (z - 1) < -1e-6) z = 1;
      const vw = base.w / from.z, cx = base.x + base.w / 2 + from.px, cy = base.y + base.h / 2 + from.py;
      animateView(viewKeeping(z, cx + (mid - .5) * vw, cy, mid, .5), 220);
    }
    const fit = () => animateView(FIT, 360);

    /* ---------- Layout of the stage ---------- */

    function layoutStage() {
      const wrapW = wrap.clientWidth, phone = phoneQuery.matches, scrolled = wrap.scrollLeft;
      svg.style.width = svg.style.height = '';
      // The desktop app shell, where the page itself does not scroll, pins the board absolutely
      // and gives it the room that is left. Elsewhere the board chooses its own height.
      appShell = getComputedStyle(svg).position === 'absolute';
      let W = wrapW, H = svg.clientHeight || 400;
      const bw = BOUNDS.x1 - BOUNDS.x0, bh = BOUNDS.y1 - BOUNDS.y0;
      if (phone) {
        // On a phone the board keeps a readable scale and scrolls sideways instead.
        const s = Math.max(.72, M.fitView(wrapW, H).s);
        W = Math.max(wrapW, Math.ceil(bw * s + 24));
        H = Math.ceil(clamp(bh * s + 24, 220, 560));
        if (W > wrapW) svg.style.width = `${W}px`;
        svg.style.height = `${H}px`;
      } else if (!appShell) {
        // On a page that scrolls, as tall as the board is at the scale its width allows.
        const s = Math.min((wrapW - 24) / bw, 1.25);
        H = Math.ceil(clamp(bh * s + 24 + (inset.top || 0) + (inset.bottom || 0), 260, Math.max(320, innerHeight * .74)));
        svg.style.height = `${H}px`;
      }
      $('scrollHint').hidden = W <= wrapW + 1;
      wrap.scrollLeft = scrolled;
      base = M.fitView(W, H, phone ? {} : inset);
      const mode = `${appShell}|${phone}`;
      if (mode !== layoutMode) Object.assign(uv, FIT);
      else Object.assign(uv, clampView(viewGoal || uv));
      layoutMode = mode;
      stopViewAnim();
      applyCamera();
    }

    // On a phone the board is wider than the screen: bring what this scene changed into view.
    function scrollToChange(k, fx, smooth) {
      if (wrap.scrollWidth <= wrap.clientWidth + 1 || k < 0) return;
      const p = plans[k], xs = [];
      const add = (n) => { xs.push(n.x, n.x + n.w); };
      for (const n of p.cards) {
        if (!fx || fx.enter.has(`n:${n.id}`)) { add(n); continue; }
        if (n.type === 'table' && p.rows.get(n.id).some((rid) => fx.enter.has(`r:${n.id}.${rid}`) || fx.flash.has(`${n.id}.${rid}`))) add(n);
        if (n.type === 'app' && (fx.enter.has(`a:${n.id}`) || p.apps.get(n.id).items.some((iid) => fx.enter.has(`i:${n.id}.${iid}`)))) add(n);
      }
      if (!xs.length) return;
      const scale = svg.clientWidth / base.w, x0 = (Math.min(...xs) - base.x) * scale, x1 = (Math.max(...xs) - base.x) * scale;
      const left = x1 - x0 > wrap.clientWidth ? x0 - 12 : (x0 + x1) / 2 - wrap.clientWidth / 2;
      wrap.scrollTo({ left: clamp(left, 0, wrap.scrollWidth - wrap.clientWidth), behavior: smooth && !reduce ? 'smooth' : 'auto' });
    }

    /* ---------- Scenes ---------- */
    // Moving to a scene draws it whole. What the previous scene did not have comes in, in order:
    // cards, rows one after another, links drawn from their start, then the app's cards and the
    // bubbles. What it no longer has fades out with the previous drawing.

    const IN = { node: 70, row: 70, rowDur: 300, link: 110, linkDur: 480, item: 90, itemDur: 320, bubble: 120, bubbleDur: 300 };

    function entrances(k, from) {
      const p = plans[k], prev = from >= 0 ? plans[from] : null;
      const enter = new Map(), flash = new Set();
      let t = 0, n = 0;
      for (const node of [...p.zones, ...p.cards]) if (!prev || !prev.show.has(node.id)) enter.set(`n:${node.id}`, IN.node * n++);
      t = n ? 140 + IN.node * (n - 1) : 40;
      n = 0;
      for (const [tid, ids] of p.rows) {
        const had = prev && prev.rows.get(tid);
        for (const rid of ids) {
          const ref = `${tid}.${rid}`;
          if (!had || !had.includes(rid)) enter.set(`r:${ref}`, t + IN.row * n++);
          else if (p.state.get(ref) === 'picked' && prev.state.get(ref) !== 'picked') flash.add(ref);
          else if (p.state.get(ref) === 'gone' && prev.state.get(ref) !== 'gone') flash.add(ref);
        }
      }
      const rowsAt = t, rowsEnd = n ? t + IN.row * (n - 1) + IN.rowDur : t;
      t = rowsEnd + 60;
      n = 0;
      const hadLinks = new Set(prev ? prev.links.map((l) => l.id) : []);
      for (const l of p.links) if (!hadLinks.has(l.id)) enter.set(`l:${l.id}`, t + IN.link * n++);
      const linksEnd = n ? t + IN.link * (n - 1) + IN.linkDur : rowsEnd;
      t = linksEnd + 80;
      n = 0;
      for (const [aid, st] of p.apps) {
        const had = prev && prev.apps.get(aid);
        if (had && (had.state !== st.state || had.sub !== st.sub || had.chip !== st.chip)) enter.set(`a:${aid}`, had.state !== st.state ? t - 40 : 60);
        for (const iid of st.items) if (!had || !had.items.includes(iid)) enter.set(`i:${aid}.${iid}`, t + IN.item * n++);
      }
      const itemsEnd = n ? t + IN.item * (n - 1) + IN.itemDur : linksEnd;
      for (const [nid, lines] of p.notes) {
        const had = prev && prev.notes.get(nid);
        if (had && JSON.stringify(had) !== JSON.stringify(lines)) enter.set(`v:${nid}`, rowsAt);
      }
      t = itemsEnd + 120;
      n = 0;
      const hadBubbles = new Set(prev ? prev.bubbles.map((b) => `${b.at}|${b.text}`) : []);
      for (const b of p.bubbles) if (!hadBubbles.has(`${b.at}|${b.text}`)) enter.set(`b:${b.at}|${b.text}`, t + IN.bubble * n++);
      return { enter, flash, rowsAt, rowsEnd, end: n ? t + IN.bubble * (n - 1) + IN.bubbleDur : itemsEnd };
    }

    // Draws scene k. `from` is the scene it follows (-1: an empty board); instant draws it settled.
    function draw(k, from, instant) {
      timers.length = 0;
      ticks = [];
      const layer = $('layer'), old = $('layerOld');
      const fx = k >= 0 && !instant ? entrances(k, from) : null;
      if (fx && from >= 0) {
        old.innerHTML = layer.innerHTML;
        old.setAttribute('class', 'fl-old');
        after(220, () => { old.innerHTML = ''; old.removeAttribute('class'); });
      } else { old.innerHTML = ''; old.removeAttribute('class'); }
      layer.innerHTML = k >= 0 ? M.sceneSvg(k, fx) : '';
      cur = k;

      // Dots that travel along a link, once it is drawn, for as long as the scene is shown.
      const p = k >= 0 ? plans[k] : null;
      dots = [];
      let html = '';
      if (p && !reduce) p.links.forEach((l, i) => {
        if (!l.dot) return;
        const g = l.geom, len = Math.hypot(g.tip[0] - g.p0[0], g.tip[1] - g.p0[1]);
        const d = fx ? fx.enter.get(`l:${l.id}`) : undefined;
        dots.push({ i, geom: g, from: clock + (d === undefined ? 0 : d + IN.linkDur) + dots.length * 170, period: 1100 + len * 2.2, el: null });
        html += `<circle class="fl-dot fl-k-${l.kind}" r="3.8" opacity="0"/>`;
      });
      $('layerDots').innerHTML = html;
      dots.forEach((d, i) => { d.el = $('layerDots').children[i]; });

      // A count badge whose number changed counts to it while the rows come in.
      if (fx && from >= 0) {
        const prev = plans[from];
        for (const g of layer.querySelectorAll('.fl-count')) {
          const was = model.table(from, g.dataset.table), to = Number(g.dataset.n);
          if (!was || !prev.show.has(g.dataset.table) || was.count === to) continue;
          const text = g.querySelector('text');
          text.textContent = M.countText(was.count, g.dataset.unit);
          ticks.push({ g, text, from: was.count, to, unit: g.dataset.unit, t0: clock + fx.rowsAt, dur: Math.max(320, fx.rowsEnd - fx.rowsAt), done: false });
        }
      }
      scrollToChange(k, fx || (k > 0 ? entrances(k, k - 1) : null), !!fx && from >= 0);
      return fx ? fx.end : 0;
    }

    /* ---------- Frame loop ---------- */

    let lastT = performance.now();
    function frame(now) {
      if (!alive) return;
      const dt = Math.min(50, now - lastT);
      lastT = now;
      for (let k = 0; k < uiAnims.length; k++) if (uiAnims[k](now)) uiAnims.splice(k--, 1);
      if (camDirty) applyCamera();
      if (!paused) {
        clock += dt;
        for (let k = 0; k < timers.length; k++) if (timers[k].at <= clock) { const t = timers.splice(k--, 1)[0]; t.fn(); }
        for (const t of ticks) {
          if (t.done || clock < t.t0) continue;
          const u = Math.min(1, (clock - t.t0) / t.dur);
          t.text.textContent = M.countText(Math.round(lerp(t.from, t.to, outCubic(u))), t.unit);
          if (u >= 1) { t.done = true; t.g.classList.add('fl-ticked'); }
        }
        for (const d of dots) {
          const u = (clock - d.from) / d.period;
          if (u < 0) continue;
          const f = u - Math.floor(u), [x, y] = M.curveAt(d.geom, inOut(f));
          d.el.setAttribute('cx', n1(x));
          d.el.setAttribute('cy', n1(y));
          d.el.setAttribute('opacity', n2(clamp(Math.min(f, 1 - f) * 8, 0, 1)));
        }
      }
      nextFrame(frame);
    }

    /* ---------- Pointer: drag, pinch, wheel and double-click ---------- */

    const ptrs = new Map();
    let gest = null, lastType = 'mouse', lastTap = null, dragEnd = -1e9;

    listen(svg, 'pointerdown', (e) => {
      lastType = e.pointerType;
      if (e.pointerType !== 'touch' && e.button !== 0) return;
      ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (ptrs.size === 1) gest = { kind: 'press', id: e.pointerId, touch: e.pointerType === 'touch', x0: e.clientX, y0: e.clientY, x: e.clientX, y: e.clientY, t0: e.timeStamp };
      else if (ptrs.size === 2 && e.pointerType === 'touch') {
        const [a, b] = [...ptrs.values()], s = boardPoint((a.x + b.x) / 2, (a.y + b.y) / 2);
        if (!s) return;
        stopViewAnim();
        svg.classList.remove('grabbing');
        gest = { kind: 'pinch', d0: Math.max(12, Math.hypot(a.x - b.x, a.y - b.y)), z0: uv.z, wx: s.wx, wy: s.wy };
        for (const id of ptrs.keys()) { try { svg.setPointerCapture(id); } catch { /* already released */ } }
      }
    });
    listen(svg, 'pointermove', (e) => {
      const p = ptrs.get(e.pointerId);
      if (!p) return;
      p.x = e.clientX;
      p.y = e.clientY;
      if (!gest) return;
      if (gest.kind === 'press') {
        if (e.pointerId !== gest.id || Math.hypot(p.x - gest.x0, p.y - gest.y0) < (gest.touch ? 8 : 4)) return;
        // At 1× one finger scrolls the page or the sideways board; the browser has it already.
        if (gest.touch && uv.z <= 1.001) { gest = null; return; }
        gest.kind = 'pan';
        try { svg.setPointerCapture(e.pointerId); } catch { /* already released */ }
        stopViewAnim();
        svg.classList.add('grabbing');
      }
      if (gest.kind === 'pan') {
        const m = svg.getScreenCTM();
        if (!m || !m.a) return;
        setView(clampView({ z: uv.z, px: uv.px - (p.x - gest.x) / m.a, py: uv.py - (p.y - gest.y) / m.a }));
        gest.x = p.x;
        gest.y = p.y;
      } else if (gest.kind === 'pinch' && ptrs.size >= 2) {
        const [a, b] = [...ptrs.values()], s = boardPoint((a.x + b.x) / 2, (a.y + b.y) / 2);
        if (s) setView(viewKeeping(gest.z0 * Math.hypot(a.x - b.x, a.y - b.y) / gest.d0, gest.wx, gest.wy, s.fx, s.fy));
      }
    });
    // Double-click or double-tap: zoomed in or out, back to the whole board; at 1×, in to 2× there.
    function doubleAt(x, y) {
      if (Math.abs(uv.z - 1) > .01 || Math.abs(uv.px) > 1 || Math.abs(uv.py) > 1) { fit(); return; }
      const s = boardPoint(x, y);
      if (s) animateView(viewKeeping(2, s.wx, s.wy, .5, .5), 360);
    }
    const onUp = (e) => {
      if (!ptrs.delete(e.pointerId)) return;
      const g = gest;
      if (g && g.kind === 'press' && g.id === e.pointerId) {
        gest = null;
        if (g.touch && e.type === 'pointerup' && e.timeStamp - g.t0 < 500) {
          if (lastTap && e.timeStamp - lastTap.t < 320 && Math.hypot(g.x0 - lastTap.x, g.y0 - lastTap.y) < 30) { lastTap = null; doubleAt(g.x0, g.y0); }
          else lastTap = { t: e.timeStamp, x: g.x0, y: g.y0 };
        }
        return;
      }
      if (g && (g.kind === 'pan' || g.kind === 'pinch')) {
        gest = null;
        dragEnd = e.timeStamp;
        lastTap = null;
        svg.classList.remove('grabbing');
      }
    };
    listen(svg, 'pointerup', onUp);
    listen(svg, 'pointercancel', onUp);
    listen(svg, 'dblclick', (e) => {
      if (lastType === 'touch' || e.timeStamp - dragEnd < 300) return;
      e.preventDefault();
      doubleAt(e.clientX, e.clientY);
    });
    // The wheel zooms where the page itself does not scroll (the desktop app shell); elsewhere it
    // scrolls the page, and only ctrl/⌘ + wheel or a trackpad pinch (a wheel with ctrlKey) zooms.
    listen(svg, 'wheel', (e) => {
      const asked = e.ctrlKey || e.metaKey;
      if (!asked && (!appShell || Math.abs(e.deltaX) > Math.abs(e.deltaY))) return;
      const dy = clamp(e.deltaY * (e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? 400 : 1), -50, 50);
      const changed = zoomAt(Math.exp(-dy * (e.ctrlKey ? .01 : .004)), e.clientX, e.clientY);
      if (changed || asked) e.preventDefault();
    }, { passive: false });
    const twoFingers = (e) => { if (e.touches.length > 1) e.preventDefault(); };
    listen(svg, 'touchstart', twoFingers, { passive: false });
    listen(svg, 'touchmove', twoFingers, { passive: false });

    const camButton = (name, fn) => listen($(name), 'click', () => { if ($(name).getAttribute('aria-disabled') !== 'true') fn(); });
    camButton('zoomInBtn', () => zoomStep(1));
    camButton('zoomOutBtn', () => zoomStep(-1));
    camButton('fitBtn', fit);

    /* ---------- Controls, text alternative, lifetime ---------- */

    function describeScene(k) {
      $('title').textContent = `Board, ${opts.titleOf ? opts.titleOf(k) : `scene ${k + 1}`}`;
      $('text').innerHTML = `<ul>${model.describe(k).map((t) => `<li>${esc(t)}</li>`).join('')}</ul>`;
    }

    function setPaused(v) {
      paused = !!v;
      svg.classList.toggle('fl-paused', paused);
      const b = $('pauseBtn');
      b.setAttribute('aria-pressed', String(paused));
      b.innerHTML = paused ? `${iconHtml('play')}<span>Resume</span>` : `${iconHtml('pause')}<span>Pause</span>`;
    }

    // Plays the arrival at scene k again, from scene `from` shown at once (-1: an empty board).
    function replay(k, from) {
      setPaused(false);
      if (reduce) return draw(k, -1, true);
      draw(from, -1, true);
      return draw(k, from, false);
    }

    listen($('replayBtn'), 'click', () => { if (opts.onReplay) opts.onReplay(); });
    listen($('pauseBtn'), 'click', () => setPaused(!paused));
    $('replayBtn').innerHTML = `${iconHtml('replay')}<span>Replay</span>`;
    listen(motionQuery, 'change', (e) => { reduce = e.matches; if (cur >= 0) draw(cur, -1, true); });
    let resizeQueued = false;
    const resizeObserver = new ResizeObserver(() => {
      if (resizeQueued) return;
      resizeQueued = true;
      nextFrame(() => { resizeQueued = false; layoutStage(); });
    });
    resizeObserver.observe(wrap);

    function destroy() {
      if (!alive) return;
      alive = false;
      life.end();
      resizeObserver.disconnect();
      timers.length = 0;
      uiAnims.length = 0;
      dots = [];
      ticks = [];
      ptrs.clear();
    }

    layoutStage();
    setPaused(false);
    nextFrame(frame);

    return {
      // Moves the board to scene k (-1: empty). instant: no animation; fit: the reader's zoom and
      // pan return to the whole board. Returns when the move ends, in ms on the stage clock.
      show(k, o = {}) {
        if (o.fit && !sameView(viewGoal || uv, FIT)) animateView(FIT, 360);
        return draw(k, cur, !!o.instant || reduce);
      },
      replay,
      text: describeScene,
      inline() {},
      untrace() {},
      pause: setPaused,
      get paused() { return paused; },
      after,
      zoom: zoomStep,
      fit,
      destroy,
    };
  }

  return { unusable, model: buildModel, parts, mount, defs: defsMarkup, colors: COLORS };
});
