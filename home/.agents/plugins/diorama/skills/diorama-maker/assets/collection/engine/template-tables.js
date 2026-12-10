/*
 * Diorama tables story ("tables"): presents a walkthrough as numbered steps on the flat board,
 * for a subject where data moves through tables, code and an app screen. Beside the board it
 * shows the code with the lines each step is about, a result card that mirrors one table, and
 * the explanation with goals and sources; it has a step strip, word budgets, automatic checks
 * and a contact sheet.
 *
 * The shell (engine/diorama.js) loads this file on demand and calls it through the format
 * contract described in the diorama-maker skill: references/templates.md. The picture is drawn
 * by the stage the template names, here "flat" (engine/stage-flat.js). The data format is in
 * references/tables-schema.md.
 */
Diorama.defineTemplate('tables', { stage: 'flat' }, (kit, stage) => {
  'use strict';

  const { esc, clamp, n1, n2, isObject, KEBAB, plainText, iconHtml, tagHtml, lifetime, plural, sheetChecks } = kit;
  const motionQuery = kit.motion;

  // The words this template shows. The shell adds its own, and the collection and the
  // walkthrough may replace any of them.
  const LABELS = {
    goals: "What you'll learn", strip: 'In this walkthrough', changes: 'What changed', back: 'Back', restart: 'Start again', chapters: {},
    sources: 'Where this comes from', sourced: 'sourced', assumed: 'assumption',
    code: 'Code', result: 'Result', phases: 'Runs as', notRun: 'not run yet',
  };
  const CHAPTER_TONE = { setup: 'gray', problem: 'red', technique: 'violet', solution: 'green', insight: 'amber', tradeoff: 'amber', recap: 'paper' };
  const CALLOUT = {
    insight: { label: 'Key idea', icon: 'bulb', tone: 'amber' },
    tip: { label: 'Good to know', icon: 'info', tone: 'green' },
    warn: { label: 'Watch out', icon: 'alert', tone: 'red' },
    next: { label: 'Next up', icon: 'arrow', tone: 'violet' },
  };
  const NODE_MAPS = [['zones', 'zone'], ['tables', 'table'], ['apps', 'app'], ['notes', 'note']];
  const BUBBLE_WORDS = 8;
  const UNSPACED = /\p{Script=Han}|\p{Script=Hiragana}|\p{Script=Katakana}|\p{Script=Thai}/gu;
  const q = (s) => JSON.stringify(String(s ?? ''));

  // Returns a reason when the data cannot be drawn at all; smaller mistakes are only warned about.
  function unusable(w) {
    if (!w || typeof w !== 'object' || Array.isArray(w)) return 'it is missing or is not a JSON object';
    if (!Array.isArray(w.steps) || !w.steps.length) return 'it has no steps';
    const k = w.steps.findIndex((s) => !isObject(s));
    if (k >= 0) return `step ${k + 1} is not an object`;
    for (const [key] of NODE_MAPS) if (w[key] !== undefined && !isObject(w[key])) return `"${key}" is not an object`;
    if (!isObject(w.tables) || !Object.keys(w.tables).length) return 'it has no "tables"';
    return null;
  }

  /* ================= Walkthrough model ================= */
  // What follows from the data alone: the steps, the picture the stage draws (one scene per
  // step), the code of each step and the automatic checks. The walkthrough view and the contact
  // sheet both draw from it. It is built once per walkthrough object, which is also why its
  // checks print only once.

  const models = new WeakMap();
  function modelOf(w) {
    let m = models.get(w);
    if (!m) {
      m = buildModel(w);
      models.set(w, m);
      m.report();
    }
    return m;
  }

  function buildModel(w) {
    const lists = [];
    const bad = (m) => lists.push(m);
    const listOf = (key, keep, what) => {
      if (w[key] == null) return [];
      if (!Array.isArray(w[key])) { bad(`the walkthrough: "${key}" is not a list, so it is ignored`); return []; }
      return w[key].filter((x, k) => keep(x) || (bad(`${key} entry ${k + 1}: the entry ${what}, so it is left out`), false));
    };
    const GOALS = listOf('goals', isObject, 'is not an object');

    const STEPS = w.steps.map((s, i) => {
      const out = { ...s };
      for (const key of ['body', 'changes']) if (s[key] != null && !Array.isArray(s[key])) { bad(`step ${i + 1}: ${key} is not a list, so it is ignored`); delete out[key]; }
      if (s.callout != null && !isObject(s.callout)) { bad(`step ${i + 1}: callout is not an object, so it is ignored`); delete out.callout; }
      return out;
    });

    // The board's nodes: the four maps as one, each node with its type. An id is used once.
    const nodes = {};
    for (const [key, type] of NODE_MAPS) {
      for (const [id, n] of Object.entries(isObject(w[key]) ? w[key] : {})) {
        if (Object.hasOwn(nodes, id)) bad(`${key}: the id ${q(id)} is already used by a ${nodes[id].type}, so this ${type} is left out (rule 1)`);
        else nodes[id] = isObject(n) ? { ...n, type } : n;
      }
    }
    const picture = stage.model({ nodes, scenes: STEPS.map((s, i) => ({ scene: s.scene, name: `step ${i + 1}` })), groups: STEPS.map((_, i) => [i]) });

    /* ---------- Code ---------- */
    // The walkthrough's code, and for each step the lines it is about and the phases that have
    // run. A step may show other text (scene.code.text); it then counts its own lines.

    const strings = (v) => (Array.isArray(v) ? v.filter((x) => typeof x === 'string') : []);
    const hasCode = isObject(w.code);
    if (w.code !== undefined && !hasCode) bad('the walkthrough: "code" is not an object, so no code is shown');
    const CODE = {
      language: hasCode && typeof w.code.language === 'string' ? w.code.language : '',
      label: hasCode && typeof w.code.label === 'string' ? w.code.label : '',
      lines: hasCode ? strings(w.code.lines) : [],
      phases: hasCode && Array.isArray(w.code.phases) ? w.code.phases.map((p) => (typeof p === 'string' ? { id: p, label: p } : p)).filter((p) => isObject(p) && typeof p.id === 'string').map((p) => ({ id: p.id, label: typeof p.label === 'string' ? p.label : p.id })) : [],
    };
    const codeFound = STEPS.map(() => []);
    const CODES = STEPS.map((s, i) => {
      const c = isObject(s.scene) && isObject(s.scene.code) ? s.scene.code : {};
      const miss = (m) => codeFound[i].push(`step ${i + 1}: ${m}`);
      if (isObject(s.scene) && s.scene.code != null && !isObject(s.scene.code)) miss('scene.code is not an object, so it is ignored');
      const lines = c.text !== undefined ? strings(c.text) : CODE.lines;
      if (c.text !== undefined && !lines.length) miss('scene.code.text is not a list of lines, so the step shows no code');
      const on = new Set();
      for (const n of Array.isArray(c.lines) ? c.lines : []) {
        if (!Number.isInteger(n) || n < 1 || n > lines.length) miss(`scene.code.lines highlights line ${q(n)}, but the code has ${plural(lines.length, 'line')} (rule 4)`);
        else on.add(n);
      }
      const phases = new Set();
      for (const id of Array.isArray(c.phases) ? c.phases : []) {
        if (!CODE.phases.some((p) => p.id === id)) miss(`scene.code.phases names ${q(id)}, which is not a phase of "code" (rule 4)`);
        else phases.add(id);
      }
      return { lines, on, phases, own: c.text !== undefined };
    });
    const RESULT = typeof w.result === 'string' ? w.result : null;

    /* ================= Automatic checks ================= */
    // Warnings: the data breaks a rule of the format (tables-schema.md). Notes: text or layout
    // over its budget. Both are listed on the contact sheet and printed to the console once.

    const isList = (para) => /^\s*<(ul|ol)\b/i.test(String(para));
    // Words as a reader sees them; null for text written mostly without spaces (Chinese, Japanese, Thai).
    function countWords(t) {
      t = t.replace(/\s+/g, ' ').trim();
      if (!t) return 0;
      const chars = t.replace(/ /g, ''), unspaced = (chars.match(UNSPACED) || []).length;
      return unspaced * 2 > chars.length ? null : t.split(' ').length;
    }
    const words = {
      text: (s) => countWords(String(s ?? '')),
      html: (h) => countWords(plainText(String(h ?? '').replace(/<\/?(?:p|li|ul|ol|div|br|h[1-6])\b[^>]*>/gi, ' '))),
    };

    // What step i shows, in a fixed form: the board, the highlighted code and the phases.
    const signature = (i) => `${picture.signature(i)}|${JSON.stringify([CODES[i].lines, [...CODES[i].on], [...CODES[i].phases]])}`;

    function runChecks() {
      const warnings = [], notes = [];
      const warn = (m) => warnings.push(m), note = (m) => notes.push(m);

      picture.shapes.forEach(warn);
      lists.forEach(warn);
      STEPS.forEach((_, i) => picture.sceneShapes[i].forEach(warn));
      if (typeof w.id !== 'string' || !KEBAB.test(w.id)) warn(`id ${JSON.stringify(w.id)} should be a kebab-case string`);
      if (w.explain !== undefined && w.explain !== 'inside' && w.explain !== 'side') warn(`explain ${JSON.stringify(w.explain)} is not "inside" or "side"; the explanation is shown inside the stage card`);
      if (w.scheme !== undefined && !kit.schemes.includes(w.scheme)) warn(`scheme ${JSON.stringify(w.scheme)} is not one of ${kit.schemes.join(', ')}; the paper scheme is used`);
      picture.wiring().forEach(warn);
      picture.values().forEach(warn);
      STEPS.forEach((_, i) => picture.rules(i).forEach(warn));
      if (w.result !== undefined && (!RESULT || !picture.has(RESULT, 'table'))) warn(`"result" names ${q(w.result)}, which is not a table, so no result card is shown (rule 1)`);
      codeFound.flat().forEach(warn);
      GOALS.forEach((g, k) => {
        if (!Number.isInteger(g.step) || g.step < 0 || g.step >= STEPS.length) warn(`goal ${k + 1} points at step index ${g.step}, which does not exist (rule 1)`);
      });
      // A count a bubble states must be the count the board shows.
      STEPS.forEach((_, i) => {
        for (const b of picture.bubbles(i)) {
          const t = picture.table(i, b.at), a = picture.app(i, b.at);
          const one = /^(\d+)\s+\S+$/.exec(b.text), pair = /^(\d+)\s+\S+\s*→\s*(\d+)\s+\S+$/.exec(b.text);
          if (t && one && Number(one[1]) !== t.count) warn(`step ${i + 1}: the bubble above ${q(b.at)} says ${q(b.text)}, but the table shows ${plural(t.count, t.unit)} (rule 5)`);
          if (a && pair && Number(pair[2]) !== a.items) warn(`step ${i + 1}: the bubble above ${q(b.at)} says ${q(b.text)}, but the screen shows ${plural(a.items, 'card')} (rule 5)`);
          const res = a && pair && RESULT ? picture.table(i, RESULT) : null;
          if (res && Number(pair[1]) !== res.count) warn(`step ${i + 1}: the bubble above ${q(b.at)} says ${q(b.text)}, but the result table holds ${plural(res.count, res.unit)} (rule 5)`);
        }
      });
      STEPS.forEach((_, i) => {
        const hits = picture.layout(i).overlaps;
        hits.slice(0, 4).forEach((h) => warn(`step ${i + 1}: ${h}; move a node or shorten the text (rule 6)`));
        if (hits.length > 4) warn(`step ${i + 1}: ${hits.length - 4} more overlap${hits.length === 5 ? '' : 's'} like these (rule 6)`);
      });

      if (w.sources !== undefined) {
        if (!Array.isArray(w.sources)) warn('"sources" should be an array of { claim, kind, source, url } entries (sources)');
        else w.sources.forEach((src, k) => {
          const claim = isObject(src) && typeof src.claim === 'string' ? src.claim.trim() : '';
          const n = `sources entry ${k + 1}${claim ? ` (${q(claim.length > 48 ? `${claim.slice(0, 47)}…` : claim)})` : ''}`;
          if (!isObject(src)) { warn(`${n} is not an object (sources)`); return; }
          if (!claim) warn(`${n} has no "claim" (sources)`);
          if (src.kind === 'data') {
            if (typeof src.source !== 'string' || !src.source.trim()) warn(`${n}: kind "data" needs a "source" that says where the value comes from; add one, or mark the entry "assumption" (sources)`);
          } else if (src.kind !== 'assumption') warn(`${n}: unknown kind ${JSON.stringify(src.kind)}; use "data" or "assumption" (sources)`);
        });
      }

      STEPS.forEach((s, i) => {
        const n = `step ${i + 1}`, body = Array.isArray(s.body) ? s.body : [];
        if (s.chapter !== 'recap' && body.length !== 2) note(`${n}: the body has ${body.length} paragraph${body.length === 1 ? '' : 's'}; a step has exactly 2`);
        body.forEach((para, k) => {
          const c = isList(para) ? null : words.html(para);
          if (c !== null && c > 40) note(`${n}: paragraph ${k + 1} has ${c} words; keep each to 40 or fewer`);
        });
        const sw = words.text(s.short), tw = words.text(s.title);
        if (sw !== null && sw > 2) note(`${n}: "short" ${q(s.short)} has ${sw} words; use 1 or 2`);
        if (tw !== null && tw > 8) note(`${n}: the title has ${tw} words; keep it to 8 or fewer`);
        if (Array.isArray(s.changes) && s.changes.length > 3) note(`${n}: "changes" has ${s.changes.length} lines; keep it to 3 or fewer`);
        for (const b of picture.bubbles(i)) {
          const bw = words.text(b.text);
          if (bw !== null && bw > BUBBLE_WORDS) note(`${n}: the bubble above ${q(b.at)} has ${bw} words; keep it to ${BUBBLE_WORDS} or fewer`);
        }
        if (i > 0 && signature(i) === signature(i - 1)) note(`${n}: the board and the code are the same as in step ${i}; a step changes something the reader can see`);
      });
      const ref = picture.reference, look = picture.layout(0);
      const px = Math.min(...STEPS.map((_, i) => picture.layout(i).smallest)) * look.zoom;
      if (px < 8) note(`at the reference stage size (${ref.W} × ${ref.H} px) the board is shown at ×${n2(look.zoom)}, so its smallest labels show at ${n1(px)} px (under 8); bring the nodes closer together or use fewer columns`);
      const hasSources = Array.isArray(w.sources) && w.sources.length > 0;
      if (picture.numbers() && !hasSources && !(typeof w.note === 'string' && w.note.trim())) {
        note('the walkthrough shows numbers (table cells and row counts) but has neither "sources" nor "note"; say where the numbers come from');
      }
      return { warnings, notes };
    }

    const checks = runChecks();
    const titleOf = (i) => `step ${i + 1}: ${STEPS[i].title || ''}`;

    return {
      STEPS, GOALS, CODE, CODES, RESULT: RESULT && picture.has(RESULT, 'table') ? RESULT : null, picture, checks, words, isList, titleOf,
      tableColor: (id) => (picture.has(id, 'table') ? (w.tables[id] && stage.colors.includes(w.tables[id].color) ? w.tables[id].color : 'gray') : null),
      report() {
        const id = w.id || 'walkthrough';
        for (const m of checks.warnings) console.warn(`[diorama] ${id}: ${m}`);
        for (const m of checks.notes) console.info(`[diorama] note: ${id}: ${m}`);
      },
    };
  }

  /* ================= Pieces shared by the page and the sheet ================= */

  // One line of code as HTML: comments, strings, numbers, words in capitals (keywords) and the
  // names of the walkthrough's tables, each in the table's colour.
  const TOKEN = /(--.*$|\/\/.*$)|('(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")|(\b\d+(?:\.\d+)?\b)|(\b[A-Z][A-Z_]+\b)|(\b[A-Za-z_][A-Za-z0-9_]*\b)/g;
  function codeHtml(line, M) {
    let out = '', last = 0;
    for (const m of line.matchAll(TOKEN)) {
      out += esc(line.slice(last, m.index));
      last = m.index + m[0].length;
      const color = m[5] ? M.tableColor(m[5]) : null;
      const cls = m[1] ? 'c' : m[2] ? 's' : m[3] ? 'n' : m[4] ? 'k' : color ? `t tt-c-${color}` : '';
      out += cls ? `<span class="tt-tk-${cls}">${esc(m[0])}</span>` : esc(m[0]);
    }
    return out + esc(line.slice(last));
  }

  // One cell of the result card: a key chip, a NULL chip or plain text.
  const cellHtml = (c) => (c.kind === 'key' ? `<span class="tt-chip tt-k${c.hue}">${esc(c.text)}</span>` : c.kind === 'null' ? `<span class="tt-null">${esc(c.text)}</span>` : esc(c.text));
  const STATE_WORD = { picked: 'picked', dim: 'not involved', new: 'new', gone: 'removed' };

  /* ================= Walkthrough view ================= */
  // One walkthrough in three regions: header, the main card and the step strip (one line: each
  // step's number with its short name beside it). The main card
  // holds the board and, around it, the code card, the result card and the explanation. With
  // "explain": "inside" (the default) they are panes on one stage surface inside one card; with
  // "side" each is a card of its own. The places are the same either way: the explanation in a
  // column beside the board, the code and the result under the board (template-tables.css).

  function viewMarkup(opts, M) {
    const S = stage.parts({ replayTitle: 'Replay this step (R)' });
    const L = opts.labels, hasCode = M.CODES.some((c) => c.lines.length), hasResult = !!M.RESULT;
    return `<div class="page tt-page">
  <header class="wt-head">
    <div>
      ${opts.crumb ? `<p class="crumb">${esc(opts.crumb)}</p>` : ''}
      <h1 data-tt="title" tabindex="-1"></h1>
      <p data-tt="question" class="question" hidden></p>
      <p data-tt="summary" class="summary"></p>
      <p data-tt="note" class="note" hidden></p>
    </div>
    <ul data-tt="pills" class="tt-pills" aria-label="About this walkthrough"></ul>
  </header>
  <div class="tt-layout" data-explain="${opts.side ? 'side' : 'inside'}">
    <div class="tt-main${opts.side ? '' : ' card'}">
      <div class="tt-grid${hasCode ? '' : ' no-code'}${hasResult ? '' : ' no-result'}">
        <section class="tt-board${opts.side ? ' card' : ''}" aria-label="Board">
          <div class="tt-controls">${S.controls}</div>
          ${S.scene}
          ${S.text}
        </section>
        <aside data-tt="pane" class="tt-explain tt-pane" aria-label="Explanation">
          <div class="tt-slot">
            <div data-tt="guide" class="tt-guide still" aria-live="polite"></div>
            <div data-tt="sizers" class="tt-sizers" aria-hidden="true" inert></div>
          </div>
          <div class="tt-nav">
            <button data-tt="backBtn" class="btn" type="button"></button>
            <button data-tt="nextBtn" class="btn primary" type="button"></button>
          </div>
          <p class="tt-kbd"><span><kbd>←</kbd> <kbd>→</kbd> step</span> · <span><kbd>R</kbd> replay</span> · <span><kbd>Space</kbd> pause</span>${opts.searchHint ? ' · <span><kbd>/</kbd> search</span>' : ''}</p>
          <details data-tt="goals" class="tt-more tt-goals" hidden>
            <summary data-tt="goalsHead"></summary>
            <ul data-tt="goalsList"></ul>
          </details>
          <details data-tt="sources" class="tt-more tt-sources" hidden>
            <summary data-tt="sourcesHead"></summary>
            <ul data-tt="sourcesList"></ul>
          </details>
        </aside>
        <section class="tt-code tt-pane" aria-labelledby="tt-code-h"${hasCode ? '' : ' hidden'}>
          <header class="tt-pane-h">
            <h2 id="tt-code-h" class="tt-pane-t">${iconHtml('file')}<span data-tt="codeLabel"></span></h2>
            <span data-tt="codeLang" class="tt-lang" hidden></span>
          </header>
          <div data-tt="codeScroll" class="tt-code-scroll" tabindex="0" role="group" aria-labelledby="tt-code-h">
            <div data-tt="codeBox" class="tt-code-box">
              <div data-tt="codeBars" aria-hidden="true"></div>
              <ol data-tt="codeLines" class="tt-code-lines"></ol>
            </div>
          </div>
          <div data-tt="phases" class="tt-phases" hidden></div>
        </section>
        <section class="tt-result tt-pane" aria-labelledby="tt-result-h"${hasResult ? '' : ' hidden'}>
          <header class="tt-pane-h">
            <h2 id="tt-result-h" class="tt-pane-t">${iconHtml('layers')}<span>${esc(L.result)}</span><span data-tt="resultName" class="tt-pane-sub"></span></h2>
            <span data-tt="resultCount" class="tt-lang"></span>
          </header>
          <div data-tt="resultBody" class="tt-result-scroll" tabindex="0" role="group" aria-labelledby="tt-result-h"></div>
        </section>
      </div>
    </div>
    <nav class="tt-strip card" aria-label="${esc(L.strip)}">
      <div data-tt="stripScroll" class="tt-strip-scroll">
        <ol data-tt="stepStrip" class="still"></ol>
      </div>
    </nav>
  </div>
</div>`;
  }

  // opts: { labels, start (0-based step), crumb, searchHint, docTitle, minutes, level, explain,
  //         prev: { title, go } | null   where Back on the first step leads,
  //         end: { label, icon, go }      what the last step's primary button does,
  //         onMove(i) }                   called after every step change, and when go() stays put
  function mount(host, w, opts) {
    const M = modelOf(w);
    const { STEPS, GOALS, CODE, CODES, RESULT, picture } = M;
    const LBL = opts.labels;
    // Where the explanation sits: the walkthrough's own "explain", else the collection's.
    const SIDE = (w.explain ?? opts.explain) === 'side';
    host.innerHTML = viewMarkup({ ...opts, side: SIDE }, M);
    const R = {};
    for (const el of host.querySelectorAll('[data-tt]')) R[el.dataset.tt] = el;
    const $ = (name) => R[name];
    let reduce = motionQuery.matches;

    // Everything asynchronous goes through life, so destroy() can cancel all of it.
    let alive = true;
    const life = lifetime();
    const later = life.later, nextFrame = life.frame, listen = life.listen;

    let S = null;          // the stage view, mounted once the regions around it are in place
    let cur = -1;          // step shown

    /* ================= Page regions ================= */

    function renderHeader() {
      document.title = opts.docTitle || w.title || 'Walkthrough';
      $('title').textContent = w.title || '';
      $('summary').textContent = w.summary || '';
      $('question').hidden = !w.question;
      $('question').textContent = w.question || '';
      if (w.note) { $('note').hidden = false; $('note').textContent = `# ${w.note}`; }
      const minutes = w.minutes ?? opts.minutes, level = w.level ?? opts.level;
      const pills = [];
      if (minutes) pills.push(['clock', `${minutes} min`, 'amber']);
      if (level) pills.push(['level', level, 'green']);
      pills.push(['layers', `${STEPS.length} steps`, 'violet']);
      $('pills').innerHTML = pills.map(([ic, t, tone]) => `<li class="pill tone-${tone}">${iconHtml(ic)}${esc(t)}</li>`).join('');
      $('goals').hidden = !GOALS.length;
      $('codeLabel').textContent = CODE.label || LBL.code;
      $('codeLang').hidden = !CODE.language;
      $('codeLang').textContent = CODE.language;
      renderSources();
    }

    // The ledger under the goals: where each fact and number comes from, collapsed by default.
    function renderSources() {
      const list = Array.isArray(w.sources) ? w.sources.filter(isObject) : [];
      $('sources').hidden = !list.length;
      if (!list.length) return;
      const kindOf = (s) => (s.kind === 'data' ? ['green', LBL.sourced] : s.kind === 'assumption' ? ['amber', LBL.assumed] : ['gray', String(s.kind ?? '?')]);
      const counts = [['data', 'green', LBL.sourced], ['assumption', 'amber', LBL.assumed]]
        .map(([kind, tone, label]) => [list.filter((s) => s.kind === kind).length, tone, label])
        .filter(([n]) => n)
        .map(([n, tone, label]) => ` · ${tagHtml(`${label} ${n}`, tone)}`).join('');
      $('sourcesHead').innerHTML = `<span class="tt-more-h">${esc(LBL.sources)}</span>${counts}`;
      $('sourcesList').innerHTML = list.map((s) => {
        const [tone, tag] = kindOf(s);
        const text = String(s.source ?? '').trim(), url = String(s.url ?? '').trim();
        const from = /^https?:\/\//i.test(url) ? `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(text || url)}</a>` : esc(text || url);
        return `<li>${tagHtml(tag, tone)}<div><p class="tt-src-claim">${esc(s.claim ?? '')}</p>${from ? `<p class="tt-src-from">${from}</p>` : ''}</div></li>`;
      }).join('');
    }

    /* ---------- Explanation ---------- */

    function renderGuide(i, dir) {
      const guide = $('guide');
      if (dir && !reduce && guide.childElementCount) {
        const old = guide.cloneNode(true);
        old.removeAttribute('data-tt');
        old.removeAttribute('aria-live');
        old.className = 'tt-guide tt-guide-old still';
        old.setAttribute('aria-hidden', 'true');
        old.inert = true;
        old.style.left = `${guide.offsetLeft}px`;
        old.style.top = `${guide.offsetTop}px`;
        old.style.width = `${guide.offsetWidth}px`;
        guide.parentNode.appendChild(old);
        later(() => old.remove(), 200);
      }
      guide.className = dir && !reduce ? 'tt-guide' : 'tt-guide still';
      guide.style.setProperty('--slide', `${dir > 0 ? 36 : -36}px`);
      guide.innerHTML = guideBlocks(i).map((b, k) => `<div class="tt-blk" style="--i:${k}">${b}</div>`).join('');
    }

    // The blocks of one step's text: head, title, body, callout, what changed.
    function guideBlocks(i) {
      const s = STEPS[i], blocks = [];
      const chapter = s.chapter || 'setup';
      blocks.push(`<div class="tt-guide-head"><span>${i + 1} / ${STEPS.length}</span><span class="badge tone-${CHAPTER_TONE[chapter] || 'gray'}">${esc(LBL.chapters[chapter] || chapter)}</span></div>`);
      blocks.push(`<h2>${esc(s.title || '')}</h2>`);
      for (const para of s.body || []) blocks.push(/^\s*<(ul|ol|p)\b/i.test(para) ? `<div class="tt-body">${para}</div>` : `<div class="tt-body"><p>${para}</p></div>`);
      if (s.callout && s.callout.text) {
        const c = CALLOUT[s.callout.kind] || CALLOUT.insight;
        blocks.push(`<div class="tt-callout tone-${c.tone}"><span class="tt-callout-icon">${iconHtml(c.icon)}</span><div><strong>${c.label}</strong><p>${s.callout.text}</p></div></div>`);
      }
      if (s.changes && s.changes.length) {
        const items = s.changes.map((line) => {
          const text0 = String(line), ch = text0.charAt(0);
          const kind = ch === '+' ? ['+', 'green', 'added'] : ch === '~' ? ['~', 'amber', 'changed'] : (ch === '−' || ch === '-') ? ['−', 'red', 'removed'] : null;
          const text = kind ? text0.slice(1).trim() : text0;
          return `<li>${kind ? `<span class="tt-mark tone-${kind[1]}" aria-hidden="true">${kind[0]}</span><span class="sr-only">${kind[2]}: </span>` : ''}<span>${esc(text)}</span></li>`;
        }).join('');
        blocks.push(`<section class="tt-changes"><h3 class="section-h">${esc(LBL.changes)}</h3><ul>${items}</ul></section>`);
      }
      return blocks;
    }

    // Every step's text, invisible, in the same place as the shown one: the slot is then as tall as
    // the longest step at any width, and Back and Next below it do not move from step to step.
    function buildSizers() {
      $('sizers').innerHTML = STEPS.map((_, i) => `<div class="tt-guide still">${guideBlocks(i).map((b) => `<div class="tt-blk">${b}</div>`).join('')}</div>`).join('');
    }

    function renderNav(i) {
      const back = $('backBtn'), next = $('nextBtn');
      const toPrev = i === 0 && opts.prev;
      back.innerHTML = `${iconHtml('back')}<span>${esc(LBL.back)}</span>`;
      back.disabled = i === 0 && !opts.prev;
      if (toPrev) back.setAttribute('aria-label', `${LBL.back}: ${opts.prev.title}`);
      else back.removeAttribute('aria-label');
      back.title = toPrev ? `${LBL.back}: ${opts.prev.title}` : '';
      if (i === STEPS.length - 1) {
        const end = opts.end || { label: LBL.restart, icon: 'replay' };
        next.innerHTML = `<span>${esc(end.label)}</span>${iconHtml(end.icon || 'arrow')}`;
      } else {
        next.innerHTML = `<span>${esc(LBL.next)}: ${esc(STEPS[i + 1].short || `step ${i + 2}`)}</span>${iconHtml('arrow')}`;
      }
    }

    // Collapsed by default, so the step's own text has the pane; the heading counts what is covered.
    let goalsAt = -1;
    function renderGoals(i) {
      const from = goalsAt, fresh = (g) => from >= 0 && !reduce && g.step > from && g.step <= i;
      goalsAt = i;
      $('goalsHead').innerHTML = `<span class="tt-more-h">${esc(LBL.goals)}</span> · <span class="tt-goals-n${GOALS.some(fresh) ? ' tt-fresh' : ''}">${GOALS.filter((g) => i >= g.step).length} / ${GOALS.length}</span>`;
      $('goalsList').innerHTML = GOALS.map((g) => {
        const done = i >= g.step;
        return `<li class="${done ? 'done' : ''}${fresh(g) ? ' pop' : ''}"><span class="tt-check" aria-hidden="true">${iconHtml('check')}</span><span>${esc(g.text)}<span class="sr-only">${done ? ' (covered)' : ''}</span></span></li>`;
      }).join('');
    }

    /* ---------- Code card ---------- */
    // The lines a step is about are marked by bars that slide from the lines of the step before;
    // under the code, the phases in the order they run, those that have run so far lit.

    let codeShown = null;
    function renderCode(i, animate) {
      const c = CODES[i], box = $('codeBox'), ol = $('codeLines');
      if (codeShown !== c.lines) {
        codeShown = c.lines;
        ol.innerHTML = c.lines.map((line, k) => `<li><span class="tt-ln" aria-hidden="true">${k + 1}</span><code>${codeHtml(line, M) || ' '}</code></li>`).join('');
        if (animate && !reduce) kit.restartAnim(ol, 'tt-swap');
      }
      [...ol.children].forEach((li, k) => {
        const on = c.on.has(k + 1);
        li.classList.toggle('on', on);
        if (on) li.setAttribute('aria-current', 'true'); else li.removeAttribute('aria-current');
      });
      // One bar per run of neighbouring lines.
      const runs = [];
      for (const n of [...c.on].sort((a, b) => a - b)) {
        const last = runs[runs.length - 1];
        if (last && last[0] + last[1] === n) last[1] += 1; else runs.push([n, 1]);
      }
      const bars = $('codeBars');
      while (bars.children.length < runs.length) {
        const b = document.createElement('div');
        b.className = 'tt-bar';
        const near = bars.lastElementChild;
        b.style.cssText = near ? near.style.cssText : `--at:${runs[0][0] - 1};--n:${runs[0][1]}`;
        b.style.opacity = '0';
        bars.appendChild(b);
      }
      box.classList.toggle('still', !animate || reduce);
      void bars.offsetWidth;
      [...bars.children].forEach((b, k) => {
        const run = runs[k];
        b.style.opacity = run ? '1' : '0';
        if (run) { b.style.setProperty('--at', run[0] - 1); b.style.setProperty('--n', run[1]); }
      });
      // Keep the first highlighted line in view where the code scrolls.
      const sc = $('codeScroll'), first = runs.length ? ol.children[runs[0][0] - 1] : null;
      if (first && sc.scrollHeight > sc.clientHeight + 1) {
        const top = first.offsetTop, bottom = top + first.offsetHeight * runs[0][1];
        if (top < sc.scrollTop || bottom > sc.scrollTop + sc.clientHeight) sc.scrollTop = Math.max(0, top - first.offsetHeight);
      }
      const ph = $('phases');
      ph.hidden = !CODE.phases.length;
      if (CODE.phases.length) {
        ph.innerHTML = `<span class="tt-ph-l">${esc(LBL.phases)}</span><ol>${CODE.phases.map((p) => {
          const on = c.phases.has(p.id), fresh = on && animate && !reduce && cur >= 0 && !CODES[cur].phases.has(p.id);
          return `<li class="${on ? 'on' : ''}${fresh ? ' tt-fresh' : ''}">${esc(p.label)}<span class="sr-only">${on ? ' (has run)' : ' (not yet)'}</span></li>`;
        }).join('')}</ol>`;
      }
    }

    /* ---------- Result card ---------- */

    function renderResult(i, animate) {
      if (!RESULT) return;
      const t = picture.table(i, RESULT), was = animate && !reduce && cur >= 0 ? picture.table(cur, RESULT) : null;
      const had = new Set(was ? was.rows.map((r) => r.id) : []);
      // The table's name, unless it only repeats the card's own heading.
      $('resultName').textContent = t && t.label.toLocaleLowerCase() !== LBL.result.toLocaleLowerCase() ? `· ${t.label}` : '';
      const count = $('resultCount'), text = t ? plural(t.count, t.unit) : LBL.notRun;
      if (count.textContent !== text) {
        count.textContent = text;
        if (animate && !reduce) kit.restartAnim(count, 'tt-fresh');
      }
      const body = $('resultBody');
      if (!t) { body.innerHTML = `<p class="tt-empty">${esc(LBL.notRun)}</p>`; return; }
      const head = `<thead><tr>${t.columns.map((c) => `<th scope="col">${esc(c.label)}</th>`).join('')}</tr></thead>`;
      const rows = t.rows.map((r, k) => {
        const fresh = animate && !reduce && !had.has(r.id);
        return `<tr class="${r.state ? `is-${r.state}` : ''}${fresh ? ' tt-row-in' : ''}" style="--i:${k}">${r.cells.map((c, j) => `<td${t.columns[j].from ? ` class="tt-c-${t.columns[j].from}"` : ''}>${j === 0 && r.state ? `<span class="sr-only">${STATE_WORD[r.state]}: </span>` : ''}${cellHtml(c)}</td>`).join('')}</tr>`;
      }).join('');
      body.innerHTML = `<table class="tt-table">${head}<tbody>${rows}</tbody></table>${t.rows.length ? '' : `<p class="tt-empty">${esc(plural(0, t.unit))}</p>`}`;
    }

    /* ---------- Step strip ---------- */

    const stripButtons = [];
    function buildStrip() {
      const ol = $('stepStrip');
      STEPS.forEach((s, k) => {
        const li = document.createElement('li'), b = document.createElement('button');
        b.type = 'button';
        b.className = 'tt-step';
        b.innerHTML = `<span class="tt-dot" aria-hidden="true">${k + 1}</span><span class="tt-step-short">${esc(s.short || `Step ${k + 1}`)}</span>`;
        b.setAttribute('aria-label', `Step ${k + 1}: ${s.short || s.title || ''}`);
        listen(b, 'click', () => go(k));
        li.appendChild(b);
        ol.appendChild(li);
        stripButtons.push(b);
      });
    }

    function renderStrip(i) {
      stripButtons.forEach((b, k) => {
        b.classList.toggle('past', k < i);
        b.parentNode.classList.toggle('reached', k <= i);
        b.classList.toggle('current', k === i);
        if (k === i) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
      });
      const sc = $('stripScroll'), b = stripButtons[i];
      if (sc.scrollWidth > sc.clientWidth) sc.scrollLeft = b.parentNode.offsetLeft - sc.clientWidth / 2 + b.offsetWidth / 2;
    }

    /* ================= Navigation ================= */

    // The step plays again from the one before it (step 1 from an empty board).
    function replay() {
      if (cur < 0) return;
      const at = cur;
      cur = at - 1;
      renderCode(at, at > 0);
      renderResult(at, at > 0);
      cur = at;
      S.replay(at, at - 1);
    }

    function go(i, opt = {}) {
      if (!alive) return;
      i = clamp(i, 0, STEPS.length - 1);
      if (i !== cur) {
        const dir = cur < 0 ? 0 : Math.sign(i - cur), animate = !opt.instant && cur >= 0;
        S.pause(false);
        renderGuide(i, opt.instant ? 0 : dir);
        $('pane').scrollTop = 0;
        renderCode(i, animate);
        renderResult(i, animate);
        cur = i;
        renderNav(i);
        renderGoals(i);
        renderStrip(i);
        S.text(i);
        S.show(i, { instant: !!opt.instant, fit: true });
      }
      if (opts.onMove) opts.onMove(i);
    }

    // The primary buttons may leave the walkthrough (previous or next one, home); keys never do.
    function back() {
      if (cur === 0 && opts.prev) opts.prev.go();
      else go(cur - 1);
    }
    function forward() {
      if (cur < STEPS.length - 1) go(cur + 1);
      else if (opts.end) opts.end.go();
      else go(0);
    }

    // ←/→ step, R replay, Space pause, + and - zoom, F fit. The shell passes on only keys not
    // typed into a field and not held with Alt, Ctrl or ⌘. Returns true when the key was used.
    function key(e) {
      if (e.key === 'ArrowRight') go(cur + 1);
      else if (e.key === 'ArrowLeft') go(cur - 1);
      else if (e.key === 'r' || e.key === 'R') replay();
      // Space always means pause, even on a focused button (Enter still activates buttons).
      else if (e.key === ' ' || e.key === 'Spacebar') S.pause(!S.paused);
      else if (e.key === '+' || e.key === '=') S.zoom(1);
      else if (e.key === '-' || e.key === '_') S.zoom(-1);
      else if (e.key === 'f' || e.key === 'F') S.fit();
      else return false;
      return true;
    }

    listen($('backBtn'), 'click', back);
    listen($('nextBtn'), 'click', forward);
    listen(motionQuery, 'change', (e) => { reduce = e.matches; });

    function destroy() {
      if (!alive) return;
      alive = false;
      S.destroy();
      life.end();
      host.innerHTML = '';
    }

    /* ================= Start ================= */

    renderHeader();
    buildSizers();
    buildStrip();
    // The stage measures the room it has, so it comes to life once the regions around it are in
    // place. Its controls lie over the top edge of the board, which the framing leaves free.
    S = stage.mount(host, picture, { titleOf: M.titleOf, onReplay: replay, inset: { top: 34 } });
    const start = clamp(Math.floor(Number(opts.start) || 0), 0, STEPS.length - 1);
    // Opening on the first step lets its cards come in; deep links open settled.
    if (start === 0) go(0);
    else go(start, { instant: true });
    nextFrame(() => nextFrame(() => { $('stepStrip').classList.remove('still'); }));

    return {
      get position() { return cur; },
      go: (i) => go(i),
      key,
      focusTitle: () => $('title').focus({ preventScroll: true }),
      destroy,
    };
  }

  /* ================= Contact sheet ================= */
  // #/<id>/sheet, a review page that the reader's UI does not link to. Every step as a still of
  // the board at the reference size, with the code lines and the result of that step and the
  // results of the automatic checks.

  function mountSheet(host, w, opts) {
    const M = modelOf(w), LBL = opts.labels;
    const { STEPS, CODE, CODES, RESULT, picture, checks } = M;
    const sources = Array.isArray(w.sources) ? w.sources.filter(isObject) : [];
    const ofKind = (kind) => sources.filter((s) => s.kind === kind).length;
    const counts = [plural(STEPS.length, 'step'), `sources: ${ofKind('data')} data, ${ofKind('assumption')} assumption`];
    const uncovered = `Not checked automatically: whether the facts and the numbers in the text are right, whether the highlighted lines are the ones the step is about, whether each “${esc(LBL.changes)}” line matches the board, and how the transitions look. Step through the walkthrough for those.`;
    const budget = (label, n, max) => (n === null ? `<span>${label} –</span>` : `<span${n > max ? ' class="over"' : ''}>${label} ${n}${n > max ? ` &gt; ${max}` : ''}</span>`);

    function tile(i) {
      const s = STEPS[i], c = CODES[i], chapter = s.chapter || 'setup';
      const still = picture.still(i), items = picture.describe(i);
      const counted = (Array.isArray(s.body) ? s.body : []).map((p, j) => (M.isList(p) ? `<span>¶${j + 1} list ${M.words.html(p) ?? '–'}</span>` : budget(`¶${j + 1}`, M.words.html(p), 40)));
      for (const b of picture.bubbles(i)) counted.push(budget('bubble', M.words.text(b.text), BUBBLE_WORDS));
      let code = '';
      if (c.lines.length) {
        const on = [...c.on].sort((a, b) => a - b);
        const ran = CODE.phases.filter((p) => c.phases.has(p.id)).map((p) => p.label);
        code = `<div class="tt-tile-code"><p class="tt-tile-l">${esc(CODE.label || LBL.code)}${c.own ? ' (this step’s own text)' : ''}${on.length ? '' : ': no line highlighted'}${ran.length ? ` · ${esc(LBL.phases.toLocaleLowerCase())} ${esc(ran.join(' › '))}` : ''}</p>`
          + (on.length ? `<ol>${on.map((n) => `<li><span class="tt-ln">${n}</span><code>${codeHtml(c.lines[n - 1], M)}</code></li>`).join('')}</ol>` : '') + '</div>';
      }
      let result = '';
      if (RESULT) {
        const t = picture.table(i, RESULT);
        result = `<p class="tt-tile-l">${esc(LBL.result)}: ${t ? `${esc(t.label)}, ${plural(t.count, t.unit)}` : esc(LBL.notRun)}</p>`
          + (t && t.rows.length ? `<ul class="tt-tile-rows">${t.rows.map((r) => `<li${r.state ? ` class="is-${r.state}"` : ''}>${r.cells.map((x) => esc(x.text)).join(' · ')}${r.state ? ` <span class="tt-tile-st">(${STATE_WORD[r.state]})</span>` : ''}</li>`).join('')}</ul>` : '');
      }
      return `<li class="tile card">
  <p class="tile-head"><span class="tile-id">${i + 1}</span><span>·</span><span>${esc(s.short || '')}</span><span>·</span><span class="badge tone-${CHAPTER_TONE[chapter] || 'gray'}">${esc(LBL.chapters[chapter] || chapter)}</span></p>
  <h2 class="tile-title"><a href="#/${encodeURIComponent(w.id)}/${i + 1}">${esc(s.title || '')}</a></h2>
  <svg class="tt-tile-scene fl-st" viewBox="${still.viewBox}" role="img" aria-label="Still of ${esc(M.titleOf(i))}" aria-describedby="tt-still-${i + 1}">${still.svg}</svg>
  <div id="tt-still-${i + 1}" class="sr-only"><ul>${items.map((t) => `<li>${esc(t)}</li>`).join('')}</ul></div>
  ${code}${result}
  <p class="tt-tile-words">words ${counted.join(' ')}</p>
</li>`;
    }

    document.title = opts.docTitle || `${w.title || 'Walkthrough'} · contact sheet`;
    host.innerHTML = `<div class="sheet">
  <svg class="tt-sheet-defs" aria-hidden="true" focusable="false"><defs>${stage.defs()}</defs></svg>
  <header class="wt-head sheet-head"><div>
    <p class="crumb">${opts.crumb ? `${esc(opts.crumb)} · ` : ''}Contact sheet</p>
    <h1 tabindex="-1">${esc(w.title || '')}</h1>
    ${w.question ? `<p class="question">${esc(w.question)}</p>` : ''}
    <p class="sheet-counts">${counts.map(esc).join(' · ')}</p>
  </div></header>
  ${sheetChecks(checks, uncovered)}
  <ol class="sheet-grid" aria-label="Every step">${STEPS.map((_, i) => tile(i)).join('')}</ol>
</div>`;
    return {
      focusTitle: () => host.querySelector('h1').focus({ preventScroll: true }),
      destroy: () => { host.innerHTML = ''; },
    };
  }

  /* ================= Positions and search ================= */

  // The positions are the steps: 0-based indexes, written 1-based in the address. With loose
  // (a collection), a number past either end means the nearest step.
  function positions(w) {
    const n = w.steps.length;
    return {
      count: n,
      first: 0,
      last: n - 1,
      parse(seg, loose) {
        if (!/^\d+$/.test(seg)) return null;
        const i = Number(seg) - 1;
        if (loose) return clamp(i, 0, n - 1);
        return i >= 0 && i < n ? i : null;
      },
      format: (i) => String(Number(i) + 1),
      label: (i) => `step ${Number(i) + 1}`,
    };
  }

  // Step titles, short labels, marked terms and bubbles, for the collection's search.
  function search(w) {
    return w.steps.map((s, i) => {
      const html = [].concat(s.body || [], s.callout && s.callout.text ? [s.callout.text] : []).join(' ');
      const terms = [...new Set([...html.matchAll(/<span\s+class=["']term["']\s*>([\s\S]*?)<\/span>/gi)].map((m) => plainText(m[1])))];
      const title = String(s.title || ''), short = String(s.short || '');
      const bubbles = isObject(s.scene) && Array.isArray(s.scene.bubbles) ? s.scene.bubbles.filter((b) => isObject(b) && typeof b.text === 'string').map((b) => b.text).join(' ') : '';
      return { at: i, title, sub: terms.join(' · '), text: `${title} ${short} ${terms.join(' ')} ${bubbles}` };
    });
  }

  return {
    labels: LABELS,
    unusable,
    prepare: (w) => { modelOf(w); },
    checks: (w) => modelOf(w).checks,
    positions,
    mount,
    mountSheet,
    search,
  };
});
