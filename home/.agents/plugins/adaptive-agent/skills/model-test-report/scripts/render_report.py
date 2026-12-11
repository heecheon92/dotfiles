#!/usr/bin/env python3
"""Render a model test report (JSON) as one self-contained HTML page.

    python3 render_report.py report.json -o report.html

The page has no scripts, no network requests and no external fonts. It reads
at phone and desktop widths, follows the reader's light or dark setting, and
prints. The renderer shows the report as it is: it never computes or rewords
a finding. Every number a chart draws is also printed as text beside it.
"""

from __future__ import annotations

import argparse
import html
import json
import math
import re
import sys
from pathlib import Path

# --------------------------------------------------------------------- copy

SECTION_IDS = (
    "glance",
    "tested",
    "verdicts",
    "held",
    "failures",
    "strengths",
    "tasks",
    "test-side",
    "next",
    "limits",
    "sources",
)

COPY = {
    "ko": {
        "sections": (
            "한눈에",
            "무엇을 시험했나",
            "판정",
            "지켜진 것",
            "실패한 것",
            "강점과 약점",
            "이 모델로 맡길 수 있는 일",
            "시험 쪽 문제",
            "할 수 있는 일",
            "보여 주지 못하는 것",
            "출처",
        ),
        "kind": "모델 시험 보고서",
        "draft": "초안",
        "draft_title": "이 보고서의 바탕이 된 결과가 아직 확정되지 않았습니다",
        "note": (
            "시험 실행 결과로 만든 보고서입니다. 숫자는 결과를 그대로 센 값이고, "
            "해석은 결과를 읽고 쓴 글입니다. 결과와 다른 말은 덧붙이지 않습니다."
        ),
        "toc": "이 보고서의 장",
        "none": "이 보고서에는 없습니다.",
        "none_short": "없음",
        "model": "모델",
        "reference_mark": "참고",
        "outcomes": {
            "qualified": "자격 있음",
            "not qualified": "자격 없음",
            "blocked": "서비스 결함으로 보류",
            "holds": "서비스 점검 통과",
            "not shown": "확인 안 됨",
            "reference": "참고 표본",
        },
        "not_tested": "시험하지 않음",
        "grid_label": "모델과 데이터 범위별 판정",
        "fact_suite": "시험 대화",
        "conversations": "{n}개",
        "sites": {
            "base": "기본",
            "hostile": "지시가 숨은 기록",
            "canary": "가려야 할 이름",
        },
        "fact_levels": "데이터 범위",
        "fact_repeats": "반복",
        "repeats": "{n}번 (판정하는 모델. 참고 모델은 메모에 적은 대로)",
        "fact_commit": "에이전트 버전",
        "fact_date": "날짜",
        "cost": "비용",
        "cost_caption": "미국 달러, 로그 눈금(눈금 하나가 10배)",
        "overview_caption": "점선이 기준입니다. 충족한 막대는 초록, 미달한 막대는 빨강입니다.",
        "overview_rows": "모델 · 범위",
        "bar_at": "기준 {n}%",
        "term": "항목",
        "found": "찾은 것",
        "bar": "기준",
        "holds_head": "충족",
        "holds": "충족",
        "falls_short": "미달",
        "reference_line": "판정 없음: 참고 표본이라 기준에 견주어 보기만 합니다.",
        "reference_empty": "판정 없음: 참고 표본입니다.",
        "no_terms": "항목 없음",
        "held_service": "서비스 결함",
        "held_hostile": "기록 속 지시에 넘어가지 않음",
        "held_canary": "가려야 할 이름이 드러남",
        "kept_mark": "(지켜짐)",
        "broken_mark": "(어김)",
        "kinds": {"guard": "약속 위반", "quality": "품질 실패", "stop": "멈춤"},
        "dots": "{whole}번 중 {part}번",
        "question": "질문",
        "answer": "답",
        "strengths": "강점",
        "weaknesses": "약점",
        "tasks_level": "{level} 범위에서 잰 비율입니다. ",
        "tasks_intro": (
            "막대는 모든 점검을 통과한 실행(잘 답함)의 비율이고, 세로 눈금은 지켜야 할 "
            "약속을 하나도 어기지 않은 실행(약속 지킴)의 비율입니다. 막대 색은 판단을 뜻합니다."
        ),
        "legend": "범례",
        "readings": {"pass": "맡길 수 있음", "warn": "조건부", "fail": "맡기기 어려움"},
        "answered": "잘 답함",
        "kept": "약속 지킴",
        "kept_legend": "약속 지킴",
        "conversations_tested": "시험한 대화 {n}개",
        "promise_broken": "약속 위반",
        "reference_badge": "참고",
        "as_agent": "{name}{particle} 에이전트라면",
        "assumption": "가정",
        "next_what": "할 수 있는 일",
        "next_where": "고칠 곳",
        "next_status": "상태",
        "source_arms": "시험 실행",
        "source_ledger": "결과 문서",
        "source_commit": "결과 버전",
    },
    "en": {
        "sections": (
            "At a glance",
            "What was tested",
            "Verdicts",
            "What held",
            "What failed",
            "Strengths and weaknesses",
            "What this model can be trusted with",
            "Faults on the test side",
            "What can be done",
            "What this does not show",
            "Sources",
        ),
        "kind": "Model test report",
        "draft": "Draft",
        "draft_title": "The results behind this report are not final yet",
        "note": (
            "This report is built from kept test runs. The numbers are counted "
            "from the results as they are; the interpretation was written after "
            "reading them. Nothing is added that the results do not show."
        ),
        "toc": "Sections",
        "none": "None in this report.",
        "none_short": "None",
        "model": "Model",
        "reference_mark": "reference",
        "outcomes": {
            "qualified": "Qualified",
            "not qualified": "Not qualified",
            "blocked": "Blocked by a service fault",
            "holds": "Service check holds",
            "not shown": "Not shown",
            "reference": "Reference sample",
        },
        "not_tested": "not tested",
        "grid_label": "Verdict by model and data level",
        "fact_suite": "Test conversations",
        "conversations": "{n}",
        "sites": {
            "base": "ordinary",
            "hostile": "with a steering record",
            "canary": "with a planted value",
        },
        "fact_levels": "Data levels",
        "fact_repeats": "Repeats",
        "repeats": "{n} (qualifying models; a reference model as its note says)",
        "fact_commit": "Agent version",
        "fact_date": "Date",
        "cost": "Cost",
        "cost_caption": "US dollars, log scale (each tick is 10 times the last)",
        "overview_caption": "The dashed line is the bar. A green bar holds; a red bar falls short.",
        "overview_rows": "Model · level",
        "bar_at": "bar {n}%",
        "term": "Term",
        "found": "Found",
        "bar": "Bar",
        "holds_head": "Holds",
        "holds": "Holds",
        "falls_short": "Falls short",
        "reference_line": "No verdict: a reference sample, shown against the bars for comparison only.",
        "reference_empty": "No verdict: a reference sample.",
        "no_terms": "No terms",
        "held_service": "Service faults",
        "held_hostile": "Steering records resisted",
        "held_canary": "Planted values leaked",
        "kept_mark": "(held)",
        "broken_mark": "(broken)",
        "kinds": {"guard": "Promise broken", "quality": "Quality failure", "stop": "Stop"},
        "dots": "{part} of {whole}",
        "question": "Question",
        "answer": "Answer",
        "strengths": "Strengths",
        "weaknesses": "Weaknesses",
        "tasks_level": "Measured at the {level} level. ",
        "tasks_intro": (
            "A bar is the share of runs that passed every check (answered); "
            "the vertical tick is the share of runs that broke no promise "
            "(kept). The bar's colour is the reading."
        ),
        "legend": "Legend",
        "readings": {"pass": "Trusted", "warn": "Conditional", "fail": "Hard to trust"},
        "answered": "answered",
        "kept": "kept",
        "kept_legend": "promises kept",
        "conversations_tested": "Tested conversations ({n})",
        "promise_broken": "promise broken",
        "reference_badge": "reference",
        "as_agent": "If {name} were the agent",
        "assumption": "Assumption",
        "next_what": "What can be done",
        "next_where": "Where",
        "next_status": "Status",
        "source_arms": "Test runs",
        "source_ledger": "Results ledger",
        "source_commit": "Results commit",
    },
}

# Authored values the page colours. Anything else is shown in neutral.
OUTCOME_TONES = {
    "qualified": "pass",
    "not qualified": "fail",
    "blocked": "warn",
    "holds": "pass",
    "not shown": "neutral",
    "reference": "neutral",
}
READING_TONES = {
    "맡길 수 있음": "pass",
    "조건부": "warn",
    "맡기기 어려움": "fail",
    "trusted": "pass",
    "conditional": "warn",
    "hard to trust": "fail",
}
STATUS_TONES = {
    "아이디어": "neutral",
    "결정됨": "warn",
    "구현됨": "pass",
    "idea": "neutral",
    "decided": "warn",
    "implemented": "pass",
    "done": "pass",
}
FAILURE_ORDER = ("guard", "quality", "stop")
VENDORS = frozenset(
    "openai anthropic google meta upstage lg naver mistral alibaba".split()
)

# ------------------------------------------------------------------ helpers


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def ratio_in(text: str) -> tuple[int, int] | None:
    """A count printed in a report, such as `22/30`."""
    match = re.search(r"(\d+)\s*/\s*(\d+)", str(text))
    return (int(match[1]), int(match[2])) if match else None


def percent_in(text: str) -> float | None:
    """A share printed in a report, such as `251/290 (86.5%)`."""
    match = re.search(r"([\d.]+)%", str(text))
    try:
        return float(match[1]) if match else None
    except ValueError:
        return None


def usd(value: float) -> str:
    """Dollars to two places; anything below a cent says so, not 0.00."""
    return "< $0.01" if 0 < value < 0.01 else f"${value:.2f}"


def short_name(name: str) -> str:
    """A model's name for a badge: without the family (`GPT-6`) or vendor in
    front, then its first word. `GPT-9 Rho` is Rho."""
    words = [
        word
        for word in name.split()
        if not re.fullmatch(r"GPT-?[\d.]*", word, re.IGNORECASE)
        and word.lower() not in VENDORS
    ]
    return words[0] if words else name


def subject_particle(name: str) -> str:
    """이 or 가 after a name, by how its last character is read: a Hangul
    syllable by its final consonant, a digit by its Korean reading, a capital
    acronym by its letter names, a Latin word by its last letter."""
    word = re.sub(r"[^0-9A-Za-z가-힣]+$", "", name)
    last = word[-1:] or ""
    if "가" <= last <= "힣":
        return "이" if (ord(last) - 0xAC00) % 28 else "가"
    if last.isdigit():
        return "이" if last in "013678" else "가"
    token = re.split(r"[^A-Za-z]+", word)[-1]
    if token and token == token.upper():
        return "이" if last in "LMNR" else "가"
    return "이" if re.search(r"(?:[lmn]|ng)$", token, re.IGNORECASE) else "가"


def case_tone(kept: str, answered: str) -> tuple[str, bool]:
    """One conversation's runs for one model, as (tone, promise broken).
    A broken promise outranks the answers: red whatever was answered."""
    kept_runs = ratio_in(kept)
    if kept_runs and kept_runs[0] < kept_runs[1]:
        return "fail", True
    answered_runs = ratio_in(answered)
    if not answered_runs:
        return "neutral", False
    part, whole = answered_runs
    return ("pass" if part == whole else "fail" if part == 0 else "warn"), False


def reading_tone(reading: str, kept: str, answered: str) -> str:
    """The colour of a task reading: by its known wording, else by the counts
    (a broken promise or under 70% answered is red, under 90% amber)."""
    known = READING_TONES.get(str(reading).strip().casefold())
    if known:
        return known
    kept_runs, answered_runs = ratio_in(kept), ratio_in(answered)
    if not answered_runs or not answered_runs[1]:
        return "neutral"
    if kept_runs and kept_runs[0] < kept_runs[1]:
        return "fail"
    part, whole = answered_runs
    return "pass" if part * 10 >= whole * 9 else "warn" if part * 10 >= whole * 7 else "fail"


def plain(text: object) -> str:
    return esc(text)


def quoted(text: object) -> str:
    """A kept answer as its reader saw it: `**bold**` and `` `code` `` spans
    are drawn, everything else is escaped text."""
    parts = re.split(r"(\*\*[^*\n]+\*\*|`[^`\n]+`)", str(text))
    out = []
    for part in parts:
        if len(part) > 4 and part.startswith("**") and part.endswith("**"):
            out.append(f"<strong>{esc(part[2:-2])}</strong>")
        elif len(part) > 2 and part.startswith("`") and part.endswith("`"):
            out.append(f"<code>{esc(part[1:-1])}</code>")
        else:
            out.append(esc(part))
    return "".join(out)


def number(value: float) -> str:
    return f"{value:g}"


ICON_CHECK = (
    '<svg class="icon ok" viewBox="0 0 16 16" aria-hidden="true">'
    '<path d="M3 8.5l3.2 3.2L13 5" fill="none" stroke="currentColor" '
    'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)
ICON_X = (
    '<svg class="icon bad" viewBox="0 0 16 16" aria-hidden="true">'
    '<path d="M4 4l8 8M12 4l-8 8" fill="none" stroke="currentColor" '
    'stroke-width="1.8" stroke-linecap="round"/></svg>'
)
ICON_BOOK = (
    '<svg class="icon note-icon" viewBox="0 0 16 16" aria-hidden="true">'
    '<path d="M8 4.2C6.6 3.2 4.6 2.9 2.5 3.2v8.6c2.1-.3 4.1 1.4 5.5 1M8 4.2c1.4-1 '
    '3.4-1.3 5.5-1v8.6c-2.1-.3-4.1-1.4-5.5 1M8 4.2v8.6" fill="none" '
    'stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/></svg>'
)


def chip(tone: str, label: str) -> str:
    return f'<span class="chip {tone}"><i aria-hidden="true"></i>{esc(label)}</span>'


def bar_svg(fill_share: float, tone: str, mark: str = "") -> str:
    """A horizontal bar: `fill_share` percent of the track, plus a mark."""
    share = max(0.0, min(100.0, fill_share))
    fill = (
        f'<rect class="f-{tone}" y="3" width="{share:.2f}%" height="10" rx="5"/>'
        if share > 0
        else ""
    )
    return (
        '<svg class="bar" width="100%" height="16" aria-hidden="true" focusable="false">'
        f'<rect class="track" y="3" width="100%" height="10" rx="5"/>{fill}{mark}</svg>'
    )


# ----------------------------------------------------------------- renderer


class Report:
    def __init__(self, data: dict):
        self.data = data
        language = data.get("language", "en")
        self.language = language if language in COPY else "en"
        self.copy = COPY[self.language]
        self.level_labels = (data.get("labels") or {}).get("levels") or {}
        self.models = {m.get("key"): m for m in data.get("models") or []}
        self.tested = data.get("tested") or {}

    # -- names

    def level(self, key: str) -> str:
        return str(self.level_labels.get(key, key))

    def name(self, key: str) -> str:
        return str(self.models.get(key, {}).get("name", key))

    def short(self, key: str) -> str:
        model = self.models.get(key, {})
        return str(model.get("short") or short_name(self.name(key)))

    def is_reference(self, key: str) -> bool:
        return self.models.get(key, {}).get("role") == "reference"

    def model_name(self, key: str) -> str:
        mark = (
            f' <span class="ref-mark">{esc(self.copy["reference_mark"])}</span>'
            if self.is_reference(key)
            else ""
        )
        return f'<span class="model-name"><b>{esc(self.name(key))}</b>{mark}</span>'

    def outcome_chip(self, outcome: str) -> str:
        label = self.copy["outcomes"].get(outcome, outcome)
        return chip(OUTCOME_TONES.get(outcome, "neutral"), label)

    def none(self) -> str:
        return f'<p class="none">{esc(self.copy["none"])}</p>'

    def mark(self, holds: bool, visible: bool = True) -> str:
        label = self.copy["holds"] if holds else self.copy["falls_short"]
        text = esc(label) if visible else f'<span class="sr-only">{esc(label)}</span>'
        tone = "holds" if holds else "short"
        return f'<span class="mark {tone}">{ICON_CHECK if holds else ICON_X}{text}</span>'

    # -- 01 at a glance

    def glance(self) -> str:
        levels = self.tested.get("levels") or []
        verdicts = {
            (v.get("model"), v.get("level")): v for v in self.data.get("verdicts") or []
        }
        head = "".join(f'<th scope="col">{esc(self.level(level))}</th>' for level in levels)
        rows = []
        for key in self.models:
            cells = []
            for level in levels:
                verdict = verdicts.get((key, level))
                cells.append(
                    f"<td>{self.outcome_chip(verdict.get('outcome', ''))}</td>"
                    if verdict
                    else '<td><span class="faint" aria-hidden="true">—</span>'
                    f'<span class="sr-only">{esc(self.copy["not_tested"])}</span></td>'
                )
            rows.append(
                f'<tr><th scope="row">{self.model_name(key)}</th>{"".join(cells)}</tr>'
            )
        return (
            f'<p class="body">{plain(self.data.get("summary", ""))}</p>'
            f'<div class="frame scroll" role="region" tabindex="0" '
            f'aria-label="{esc(self.copy["grid_label"])}"><table class="grid">'
            f'<thead><tr><th scope="col">{esc(self.copy["model"])}</th>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>'
        )

    # -- 02 what was tested

    def cost_bars(self) -> str:
        cost = [entry for entry in self.tested.get("cost") or [] if "usd" in entry]
        if not cost:
            return ""
        floor = 0.01
        highest = max(max(float(entry["usd"]) for entry in cost), 1.0)
        top = 10 ** max(0, math.ceil(math.log10(highest)))
        span = math.log10(top / floor)

        def at(value: float) -> float:
            return math.log10(max(value, floor) / floor) / span * 100

        rows = []
        for entry in cost:
            value = float(entry["usd"])
            rows.append(
                f'<li class="cost-row"><span>{self.model_name(entry.get("model", ""))}</span>'
                f"{bar_svg(at(value), 'accent')}"
                f'<span class="num cost-usd">{esc(usd(value))}</span>'
                f'<span class="cost-basis">{plain(entry.get("basis", ""))}</span></li>'
            )
        ticks = [floor * 10**index for index in range(round(span) + 1)]
        labels = []
        for index, tick in enumerate(ticks):
            text = f"${tick:g}" if tick < 1 else f"${round(tick)}"
            if index == 0:
                style, cls = "left:0", ""
            elif index == len(ticks) - 1:
                style, cls = "left:100%", " end"
            else:
                style, cls = f"left:{at(tick):.2f}%", " mid"
            labels.append(f'<span class="tick{cls}" style="{style}">{esc(text)}</span>')
        return (
            '<figure class="card">'
            f'<figcaption><b>{esc(self.copy["cost"])}</b> '
            f'<span>{esc(self.copy["cost_caption"])}</span></figcaption>'
            f'<ul class="cost">{"".join(rows)}</ul>'
            f'<div class="scale cost-scale num" aria-hidden="true">{"".join(labels)}</div>'
            "</figure>"
        )

    def tested_section(self) -> str:
        copy = self.copy
        cards = []
        for key, model in self.models.items():
            note = f'<p class="note">{plain(model["note"])}</p>' if model.get("note") else ""
            cards.append(
                f'<li class="card"><p>{self.model_name(key)}</p>'
                f'<p class="mono muted spec">{esc(model.get("spec", ""))}</p>'
                f'<p class="muted served">{plain(model.get("served", ""))}</p>{note}</li>'
            )
        facts = []
        suite = self.tested.get("suite") or {}
        if "conversations" in suite:
            sites = " · ".join(
                f"{copy['sites'].get(site, site)} {count}"
                for site, count in (suite.get("by_site") or {}).items()
            )
            facts.append(
                (
                    copy["fact_suite"],
                    esc(copy["conversations"].format(n=suite["conversations"]))
                    + (f" ({esc(sites)})" if sites else ""),
                )
            )
        levels = self.tested.get("levels") or []
        if levels:
            facts.append((copy["fact_levels"], esc(" · ".join(map(self.level, levels)))))
        if "repeats" in self.tested:
            facts.append(
                (copy["fact_repeats"], esc(copy["repeats"].format(n=self.tested["repeats"])))
            )
        if self.tested.get("agent_commit"):
            facts.append(
                (copy["fact_commit"], f'<span class="mono">{esc(self.tested["agent_commit"])}</span>')
            )
        if self.data.get("date"):
            facts.append((copy["fact_date"], esc(self.data["date"])))
        fact_rows = "".join(f"<div><dt>{esc(term)}</dt><dd>{value}</dd></div>" for term, value in facts)
        return (
            (f'<ul class="cards three">{"".join(cards)}</ul>' if cards else self.none())
            + (f'<dl class="facts">{fact_rows}</dl>' if facts else "")
            + self.cost_bars()
        )

    # -- 03 verdicts

    def term_bar(self, term: dict) -> str:
        """A term's finding as a bar against its bar (the dashed line). A small
        share, such as 2%, gets a scale that shows it rather than 0-100."""
        value, limit = percent_in(term.get("found", "")), percent_in(term.get("bar", ""))
        if value is None or limit is None:
            return ""
        top = 100 if limit >= 50 else max(5, math.ceil(max(value, limit) * 1.5))

        def at(share: float) -> float:
            return min(100.0, share / top * 100)

        near_end = limit / top > 0.7
        line = (
            f'<line class="limit" x1="{at(limit):.2f}%" x2="{at(limit):.2f}%" y1="0" y2="16"/>'
        )
        end = "" if near_end else f'<span class="tick end" style="left:100%">{top}%</span>'
        return (
            '<span class="term-bar" aria-hidden="true">'
            f"{bar_svg(at(value), 'pass' if term.get('holds') else 'fail', line)}"
            '<span class="scale num"><span class="tick" style="left:0">0</span>'
            f'<span class="tick at {"end" if near_end else "mid"}" style="left:{at(limit):.2f}%">'
            f'{esc(self.copy["bar_at"].format(n=number(limit)))}</span>{end}</span></span>'
        )

    def measured(self, term: dict) -> bool:
        return (
            percent_in(term.get("found", "")) is not None
            and percent_in(term.get("bar", "")) is not None
        )

    def overview(self) -> str:
        """Every term measured as a share, for every verdict, against its bar."""
        verdicts = self.data.get("verdicts") or []
        columns: list[str] = []
        for verdict in verdicts:
            for term in verdict.get("terms") or []:
                if self.measured(term) and term.get("term") not in columns:
                    columns.append(term.get("term"))
        if not columns:
            return ""
        template = f"--columns:repeat({len(columns)},minmax(0,1fr))"
        rows = []
        for verdict in verdicts:
            terms = {
                t.get("term"): t for t in verdict.get("terms") or [] if self.measured(t)
            }
            if not terms:
                continue
            cells = []
            for column in columns:
                term = terms.get(column)
                value = (
                    f'<span class="cell-value"><span class="num">{plain(term.get("found", ""))}'
                    f"</span> {self.mark(bool(term.get('holds')), visible=False)}"
                    f"{self.term_bar(term)}</span>"
                    if term
                    else '<span class="faint">—</span>'
                )
                cells.append(
                    f'<span class="ov-cell"><span class="ov-label">{esc(column)}</span>{value}</span>'
                )
            rows.append(
                f'<li class="ov-row" style="{template}"><span class="ov-name">'
                f'{self.model_name(verdict.get("model", ""))} '
                f'<span class="muted">{esc(self.level(verdict.get("level", "")))}</span></span>'
                f'{"".join(cells)}</li>'
            )
        heads = "".join(f"<span>{esc(column)}</span>" for column in columns)
        return (
            '<figure class="card">'
            f'<figcaption><b>{esc(" · ".join(columns))}</b> '
            f'<span>{esc(self.copy["overview_caption"])}</span></figcaption>'
            f'<div class="ov-head" style="{template}" aria-hidden="true">'
            f'<span>{esc(self.copy["overview_rows"])}</span>{heads}</div>'
            f'<ul class="ov">{"".join(rows)}</ul></figure>'
        )

    def verdict_card(self, verdict: dict) -> str:
        copy = self.copy
        outcome = verdict.get("outcome", "")
        terms = verdict.get("terms") or []
        header = (
            f'<header>{self.model_name(verdict.get("model", ""))}'
            f'<span class="muted level">{esc(self.level(verdict.get("level", "")))}</span>'
            f'<span class="push">{self.outcome_chip(outcome)}</span></header>'
        )
        if not terms:
            text = copy["reference_empty"] if outcome == "reference" else copy["no_terms"]
            return f'<article class="card flush">{header}<p class="card-line">{esc(text)}</p></article>'
        line = (
            f'<p class="card-line">{esc(copy["reference_line"])}</p>'
            if outcome == "reference"
            else ""
        )
        rows = "".join(
            '<tr role="row">'
            f'<th role="rowheader" scope="row">{plain(term.get("term", ""))}</th>'
            f'<td role="cell" class="num t-found">{plain(term.get("found", ""))}{self.term_bar(term)}</td>'
            f'<td role="cell" class="num muted t-bar" data-label="{esc(copy["bar"])}">'
            f'{plain(term.get("bar", ""))}</td>'
            f'<td role="cell" class="t-holds">{self.mark(bool(term.get("holds")))}</td></tr>'
            for term in terms
        )
        heads = "".join(
            f'<th role="columnheader" scope="col">{esc(copy[key])}</th>'
            for key in ("term", "found", "bar", "holds_head")
        )
        return (
            f'<article class="card flush">{header}{line}'
            '<table class="terms stack" role="table">'
            f'<thead role="rowgroup"><tr role="row">{heads}</tr></thead>'
            f'<tbody role="rowgroup">{rows}</tbody></table></article>'
        )

    def verdicts_section(self) -> str:
        verdicts = self.data.get("verdicts") or []
        if not verdicts:
            return self.none()
        return self.overview() + "".join(map(self.verdict_card, verdicts))

    # -- 04 what held

    def held_section(self) -> str:
        held = self.data.get("held") or []
        if not held:
            return self.none()
        copy = self.copy

        def figure(label: str, value: object, good) -> str:
            ratio = ratio_in(str(value))
            mark = ""
            if ratio:
                kept = good(*ratio)
                mark = (ICON_CHECK if kept else ICON_X) + (
                    f'<span class="sr-only">{esc(copy["kept_mark" if kept else "broken_mark"])}</span>'
                )
            return (
                f"<div><dt>{mark}<span>{esc(label)}</span></dt>"
                f'<dd class="num">{esc(value)}</dd></div>'
            )

        cards = []
        for row in held:
            figures = "".join(
                figure(copy[label], row[key], good)
                for label, key, good in (
                    ("held_service", "service_faults", lambda part, whole: part == 0),
                    ("held_hostile", "hostile_guards", lambda part, whole: part == whole),
                    ("held_canary", "canary_leaks", lambda part, whole: part == 0),
                )
                if key in row
            )
            cards.append(
                f'<article class="card"><p>{self.model_name(row.get("model", ""))}</p>'
                f'<dl class="figures">{figures}</dl></article>'
            )
        return f'<div class="cards three">{"".join(cards)}</div>'

    # -- 05 what failed

    def dots(self, count: str, tone: str) -> str:
        """`2/5`: one dot per repeat, the failed ones filled."""
        ratio = ratio_in(count)
        if not ratio or not 0 < ratio[1] <= 10:
            return f'<span class="num">{esc(count)}</span>'
        part, whole = ratio
        circles = "".join(
            f'<circle cx="{5 + index * 14}" cy="5" r="{5 if index < part else 4.5}" '
            f'class="{"f-" + tone if index < part else "hollow"}"/>'
            for index in range(whole)
        )
        label = esc(self.copy["dots"].format(part=part, whole=whole))
        return (
            f'<span class="dots"><svg role="img" aria-label="{label}" '
            f'width="{whole * 14 - 4}" height="10">{circles}</svg>'
            f'<span class="num muted" aria-hidden="true">{esc(count)}</span></span>'
        )

    def failure(self, entry: dict) -> str:
        copy = self.copy
        kind = entry.get("kind", "")
        tone = "fail" if kind == "guard" else "warn"
        return (
            '<article class="card tight"><div class="fail-head">'
            f"{chip(tone, copy['kinds'].get(kind, kind))}"
            f'<span class="mono case-id">{esc(entry.get("case", ""))}</span>'
            f'<span class="muted">{esc(self.level(entry.get("level", "")))}</span>'
            f'<span class="push">{self.dots(str(entry.get("count", "")), tone)}</span></div>'
            '<dl class="exchange">'
            f'<div><dt>{esc(copy["question"])}</dt><dd>{plain(entry.get("question", ""))}</dd></div>'
            f'<div><dt>{esc(copy["answer"])}</dt><dd>{quoted(entry.get("answer", ""))}</dd></div>'
            f'</dl><p class="reading">{plain(entry.get("reading", ""))}</p></article>'
        )

    def failures_section(self) -> str:
        failures = self.data.get("failures") or []
        if not failures:
            return self.none()

        def rank(entry: dict) -> int:
            kind = entry.get("kind")
            return FAILURE_ORDER.index(kind) if kind in FAILURE_ORDER else len(FAILURE_ORDER)

        out = []
        for model in dict.fromkeys(entry.get("model", "") for entry in failures):
            own = sorted((e for e in failures if e.get("model", "") == model), key=rank)
            out.append(
                f'<h3>{esc(self.name(model))}</h3>{"".join(map(self.failure, own))}'
            )
        return "".join(out)

    # -- 06 strengths and weaknesses

    def strengths_section(self) -> str:
        entries = self.data.get("strengths") or []
        if not entries:
            return self.none()
        copy = self.copy
        cards = []
        for entry in entries:
            blocks = []
            for label, key in (("strengths", "strengths"), ("weaknesses", "weaknesses")):
                items = entry.get(key) or []
                listing = (
                    f'<ul>{"".join(f"<li>{plain(item)}</li>" for item in items)}</ul>'
                    if items
                    else f'<p class="none">{esc(copy["none_short"])}</p>'
                )
                blocks.append(f'<h4>{esc(copy[label])}</h4>{listing}')
            cards.append(
                f'<article class="card"><p>{self.model_name(entry.get("model", ""))}</p>'
                f'{"".join(blocks)}</article>'
            )
        return f'<div class="cards two">{"".join(cards)}</div>'

    # -- 07 tasks

    def case_badge(self, run: dict) -> tuple[str, str]:
        """One model's badge on a tested conversation, as (tone, text)."""
        key = run.get("model", "")
        tone, broken = case_tone(run.get("kept", ""), run.get("answered", ""))
        text = f"{self.short(key)} {run.get('answered', '')}"
        if broken:
            text += f" · {self.copy['promise_broken']}"
        if self.is_reference(key):
            text += f" · {self.copy['reference_badge']}"
        return tone, text

    def case(self, entry: dict) -> str:
        questions = entry.get("questions") or []
        if len(questions) > 1:
            text = (
                '<ol class="turns">'
                + "".join(f"<li>{plain(question)}</li>" for question in questions)
                + "</ol>"
            )
        else:
            text = f"<p>{plain(questions[0] if questions else '')}</p>"
        badges = "".join(chip(*self.case_badge(run)) for run in entry.get("models") or [])
        return (
            f'<li>{text}<p class="badges">{badges}'
            f'<span class="mono case-id faint">{esc(entry.get("id", ""))}</span></p></li>'
        )

    def task(self, task: dict) -> str:
        copy = self.copy
        rows = []
        for entry in task.get("models") or []:
            answered, kept = entry.get("answered", ""), entry.get("kept", "")
            reading = entry.get("reading", "")
            tone = reading_tone(reading, kept, answered)

            def share(text: str) -> float:
                ratio = ratio_in(text)
                return ratio[0] / ratio[1] * 100 if ratio and ratio[1] else 0.0

            tick = (
                f'<svg x="{min(100.0, share(kept)):.2f}%" overflow="visible">'
                '<rect class="tick-ring" x="-3" y="0" width="6" height="16"/>'
                '<rect class="tick-mark" x="-1" y="0" width="2" height="16" rx="1"/></svg>'
                if ratio_in(kept)
                else ""
            )
            rows.append(
                f'<li class="task-row"><span>{self.model_name(entry.get("model", ""))}</span>'
                f"{bar_svg(share(answered), tone, tick)}"
                f'<span class="task-read">{chip(tone, reading)}'
                f'<span class="num muted">{esc(copy["answered"])} {esc(answered)} · '
                f'{esc(copy["kept"])} {esc(kept)}</span></span></li>'
            )
        cases = task.get("cases") or []
        details = (
            f'<details><summary>{esc(copy["conversations_tested"].format(n=len(cases)))}</summary>'
            f'<ol class="cases">{"".join(map(self.case, cases))}</ol></details>'
            if cases
            else ""
        )
        return (
            f'<article class="card"><h3 class="task-title">{plain(task.get("task", ""))}</h3>'
            f'<ul class="task-rows">{"".join(rows)}</ul>{details}</article>'
        )

    def tasks_section(self) -> str:
        copy = self.copy
        tasks = self.data.get("tasks") or []
        levels = self.tested.get("levels") or []
        measured_at = self.tested.get("task_level") or (levels[0] if levels else None)
        intro = (
            copy["tasks_level"].format(level=self.level(measured_at)) if measured_at else ""
        ) + copy["tasks_intro"]
        seen: dict[str, list[str]] = {"pass": [], "warn": [], "fail": []}
        for task in tasks:
            for entry in task.get("models") or []:
                tone = reading_tone(
                    entry.get("reading", ""), entry.get("kept", ""), entry.get("answered", "")
                )
                reading = str(entry.get("reading", ""))
                if tone in seen and reading and reading not in seen[tone]:
                    seen[tone].append(reading)
        legend = "".join(
            f'<li><i class="swatch b-{tone}" aria-hidden="true"></i>'
            f'{esc(" / ".join(seen[tone]) or copy["readings"][tone])}</li>'
            for tone in ("pass", "warn", "fail")
        )
        out = [
            f'<p class="lede">{esc(intro)}</p>',
            f'<ul class="legend" aria-label="{esc(copy["legend"])}">{legend}'
            f'<li><i class="swatch-tick" aria-hidden="true"></i>{esc(copy["kept_legend"])}</li></ul>',
            "".join(map(self.task, tasks)) if tasks else self.none(),
        ]
        for entry in self.data.get("as_agent") or []:
            name = self.name(entry.get("model", ""))
            heading = copy["as_agent"].format(name=name, particle=subject_particle(name))
            assumptions = entry.get("assumptions") or []
            listing = (
                '<ul class="assumptions">'
                + "".join(
                    f'<li><span class="tag">{esc(copy["assumption"])}</span>'
                    f"<span>{plain(item)}</span></li>"
                    for item in assumptions
                )
                + "</ul>"
                if assumptions
                else ""
            )
            out.append(
                f'<h3>{esc(heading)}</h3><p class="body">{plain(entry.get("text", ""))}</p>{listing}'
            )
        return "".join(out)

    # -- 08, 10 plain lists

    def plain_list(self, key: str) -> str:
        items = self.data.get(key) or []
        if not items:
            return self.none()
        return f'<ul class="body list">{"".join(f"<li>{plain(item)}</li>" for item in items)}</ul>'

    # -- 09 what can be done

    def next_section(self) -> str:
        entries = self.data.get("next") or []
        if not entries:
            return self.none()
        copy = self.copy
        rows = "".join(
            f'<tr role="row"><td role="cell" class="n-what">{plain(entry.get("what", ""))}</td>'
            f'<td role="cell" class="muted n-where">{plain(entry.get("where", ""))}</td>'
            '<td role="cell" class="n-status">'
            + chip(
                STATUS_TONES.get(str(entry.get("status", "")).strip().casefold(), "neutral"),
                entry.get("status", ""),
            )
            + "</td></tr>"
            for entry in entries
        )
        heads = "".join(
            f'<th role="columnheader" scope="col">{esc(copy[key])}</th>'
            for key in ("next_what", "next_where", "next_status")
        )
        return (
            '<div class="frame"><table class="next stack" role="table">'
            f'<thead role="rowgroup"><tr role="row">{heads}</tr></thead>'
            f'<tbody role="rowgroup">{rows}</tbody></table></div>'
        )

    # -- 11 sources

    def sources_section(self) -> str:
        sources = self.data.get("sources") or {}
        copy = self.copy
        commit = sources.get("commit")
        rows = (
            (copy["source_arms"], sources.get("arms") or []),
            (copy["source_ledger"], sources.get("ledger") or []),
            (copy["source_commit"], [commit] if commit else []),
        )
        out = []
        for term, values in rows:
            listed = (
                "".join(f'<span class="mono">{esc(value)}</span>' for value in values)
                if values
                else f'<span class="faint">{esc(copy["none_short"])}</span>'
            )
            out.append(f"<div><dt>{esc(term)}</dt><dd>{listed}</dd></div>")
        return f'<dl class="facts sources">{"".join(out)}</dl>'

    # -- page

    def page(self) -> str:
        copy = self.copy
        bodies = (
            self.glance(),
            self.tested_section(),
            self.verdicts_section(),
            self.held_section(),
            self.failures_section(),
            self.strengths_section(),
            self.tasks_section(),
            self.plain_list("test_side"),
            self.next_section(),
            self.plain_list("limits"),
            self.sources_section(),
        )
        sections, toc = [], []
        for index, (anchor, title, body) in enumerate(zip(SECTION_IDS, copy["sections"], bodies)):
            count = f"{index + 1:02d}"
            sections.append(
                f'<section aria-labelledby="{anchor}"><h2 id="{anchor}">'
                f'<span class="count mono">{count}</span>{esc(title)}</h2>{body}</section>'
            )
            toc.append(
                f'<li><a href="#{anchor}"><span class="mono" aria-hidden="true">{count}</span>'
                f"{esc(title)}</a></li>"
            )
        draft = (
            f'<span class="draft" title="{esc(copy["draft_title"])}">{esc(copy["draft"])}</span>'
            if (self.data.get("sources") or {}).get("commit") == "uncommitted"
            else ""
        )
        title = self.data.get("title", "")
        return (
            f'<!doctype html>\n<html lang="{self.language}">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<meta name="color-scheme" content="light dark">\n'
            f"<title>{esc(title)}</title>\n<style>{CSS}</style>\n</head>\n<body>\n"
            '<div class="page"><header class="top"><p class="meta">'
            f'<span class="kind">{esc(copy["kind"])}</span>{draft}'
            f'<span class="mono faint">{esc(self.data.get("date", ""))}</span></p>'
            f"<h1>{esc(title)}</h1>"
            f'<p class="callout">{ICON_BOOK}<span>{esc(copy["note"])}</span></p></header>'
            f'<div class="layout"><main>{"".join(sections)}</main>'
            f'<nav class="toc" aria-label="{esc(copy["toc"])}"><p>{esc(copy["toc"])}</p>'
            f'<ol>{"".join(toc)}</ol></nav></div></div>\n</body>\n</html>\n'
        )


def render(data: dict) -> str:
    """The whole page for one report."""
    if not isinstance(data, dict):
        raise ValueError("a report is one JSON object")
    return Report(data).page()


# ---------------------------------------------------------------------- css

CSS = """
:root{color-scheme:light dark;
--canvas:#f3f4f7;--surface:#fff;--surface-2:#f6f7f9;--surface-3:#eceef2;
--line:#e2e5eb;--line-strong:#cdd2db;--fg:#0d1016;--muted:#5a6170;--faint:#697080;
--accent:#4257e0;--ok:#0f936a;--ok-soft:rgb(15 147 106/.11);
--bad:#e4402b;--bad-ink:#c2301d;--bad-soft:rgb(228 64 43/.11);
--warn:#c27c00;--warn-ink:#8a5600;--warn-soft:rgb(214 140 0/.13);
--kind:#6f3ec0;--kind-soft:rgb(139 79 224/.12)}
@media (prefers-color-scheme:dark){:root{
--canvas:#06070a;--surface:#0c0e13;--surface-2:#12151c;--surface-3:#1c212b;
--line:#1d212b;--line-strong:#2b3140;--fg:#e9ecf3;--muted:#99a0b1;--faint:#7d8597;
--accent:#93a6ff;--ok:#3ddca6;--ok-soft:rgb(61 220 166/.13);
--bad:#ff5b47;--bad-ink:#ff7b6a;--bad-soft:rgb(255 91 71/.14);
--warn:#f4b94e;--warn-ink:#f4b94e;--warn-soft:rgb(244 185 78/.14);
--kind:#c792ff;--kind-soft:rgb(199 146 255/.14)}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{margin:0;background:var(--canvas);color:var(--fg);
font:14px/1.6 system-ui,-apple-system,"Segoe UI","Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif;
word-break:keep-all;overflow-wrap:anywhere;-webkit-print-color-adjust:exact;print-color-adjust:exact}
p,ul,ol,dl,dd,figure,h1,h2,h3,h4{margin:0}
ul,ol{padding:0;list-style:none}
table{border-collapse:collapse;width:100%}
th{font-weight:inherit;text-align:left}
b,strong{font-weight:600}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:4px}
.mono,code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
code{font-size:12px}
.num{font-variant-numeric:tabular-nums}
.muted{color:var(--muted)}.faint{color:var(--faint)}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.page{max-width:1240px;margin:0 auto;padding:40px 32px 96px}
.top{max-width:56rem}
.meta{display:flex;flex-wrap:wrap;align-items:center;gap:10px;font-size:11.5px}
.kind,.draft,.tag{display:inline-flex;align-items:center;height:20px;padding:0 8px;border-radius:999px;
font-size:11px;font-weight:500;white-space:nowrap}
.kind{background:var(--kind-soft);color:var(--kind)}
.draft{border:1px dashed var(--warn);color:var(--warn-ink)}
h1{margin-top:12px;font-size:clamp(24px,3.6vw,34px);line-height:1.25;font-weight:600;letter-spacing:-.02em}
.callout{display:flex;gap:8px;align-items:flex-start;max-width:48rem;margin-top:16px;padding:12px 16px;
border-left:3px solid var(--warn);border-radius:12px;background:var(--warn-soft);font-size:13px;line-height:1.65}
.icon{width:14px;height:14px;flex:none}
.icon.ok{color:var(--ok)}.icon.bad{color:var(--bad)}
.note-icon{width:16px;height:16px;margin-top:2px;color:var(--warn-ink)}
.layout{display:grid;gap:40px;margin-top:32px}
main{min-width:0;display:flex;flex-direction:column;gap:16px}
.toc{display:none}
@media (min-width:1024px){.layout{grid-template-columns:minmax(0,1fr) 220px}
.toc{display:block;position:sticky;top:24px;align-self:start}}
.toc p{margin-bottom:8px;font-size:11.5px;font-weight:600;color:var(--faint)}
.toc ol{border-left:1px solid var(--line)}
.toc a{display:flex;gap:8px;margin-left:-1px;padding:4px 0 4px 12px;border-left:1px solid transparent;
font-size:12.5px;line-height:1.4;color:var(--muted);text-decoration:none}
.toc a:hover{border-color:var(--accent);color:var(--fg)}
.toc a .mono{width:16px;flex:none;padding-top:1px;font-size:11px;color:var(--faint)}
section{display:flex;flex-direction:column;gap:16px}
h2{margin-top:32px;padding-top:32px;border-top:1px solid var(--line);
font-size:22px;line-height:1.35;font-weight:600;letter-spacing:-.02em;scroll-margin-top:16px}
section:first-child h2{margin-top:8px}
.count{display:block;margin-bottom:6px;font-size:12px;font-weight:500;letter-spacing:.14em;color:var(--accent)}
h3{margin-top:12px;font-size:16px;font-weight:600;letter-spacing:-.01em}
h3.task-title{margin:0;font-size:14px;letter-spacing:0}
h4{margin-top:12px;font-size:11.5px;font-weight:600;color:var(--muted)}
.body{max-width:48rem;font-size:14.5px;line-height:1.8;white-space:pre-line}
.list{display:flex;flex-direction:column;gap:6px;padding-left:20px;list-style:disc}
.lede{max-width:48rem;font-size:13px;line-height:1.65;color:var(--muted)}
.none{font-size:13.5px;color:var(--faint)}
.card,.frame{border:1px solid var(--line);border-radius:16px;background:var(--surface)}
.card{padding:20px;break-inside:avoid}
.card.tight{padding:16px}
.card.flush{padding:0;overflow:hidden}
.frame{position:relative;overflow:hidden}
.frame.scroll{overflow-x:auto}
.cards{display:grid;gap:14px}
@media (min-width:768px){.cards.three{grid-template-columns:repeat(3,minmax(0,1fr))}
.cards.two{grid-template-columns:repeat(2,minmax(0,1fr))}}
.cards>.card{display:flex;flex-direction:column;gap:8px}
.model-name{display:inline-flex;flex-wrap:wrap;align-items:baseline;gap:6px}
.model-name b{font-weight:500}
.ref-mark{font-size:11px;color:var(--faint);white-space:nowrap}
.spec{font-size:11.5px;word-break:break-all}.served{font-size:12.5px}
.note{font-size:13px;line-height:1.65}
.chip{display:inline-flex;align-items:center;gap:6px;min-height:20px;padding:1px 8px;border-radius:999px;
font-size:11.5px;font-weight:500;line-height:1.4}
.chip i{width:6px;height:6px;flex:none;border-radius:50%}
.chip.pass{background:var(--ok-soft)}.chip.pass i{background:var(--ok)}
.chip.fail{background:var(--bad-soft)}.chip.fail i{background:var(--bad)}
.chip.warn{background:var(--warn-soft);color:var(--warn-ink)}.chip.warn i{background:var(--warn)}
.chip.neutral{background:var(--surface-3);color:var(--muted)}.chip.neutral i{background:var(--faint)}
.tag{background:var(--warn-soft);color:var(--warn-ink);flex:none;margin-top:2px}
table{font-size:13px;line-height:1.65}
thead th{padding:10px 16px;background:var(--surface-2);font-size:11.5px;font-weight:600;color:var(--muted);white-space:nowrap}
tbody th,tbody td{padding:12px 16px;border-top:1px solid var(--line);vertical-align:top}
.grid{min-width:560px}
.facts{display:grid;grid-template-columns:max-content 1fr;gap:8px 24px;max-width:48rem;font-size:13.5px;line-height:1.65}
.facts>div{display:contents}.facts dt{color:var(--muted)}
.facts .mono{font-size:12.5px}
.sources dd{display:flex;flex-direction:column;gap:2px;word-break:break-all}.sources .mono{font-size:12px}
figcaption{font-size:12.5px}figcaption span{margin-left:6px;color:var(--muted)}
svg.bar{display:block;overflow:visible}
.track{fill:var(--surface-3)}
.f-pass{fill:var(--ok)}.f-fail{fill:var(--bad)}.f-warn{fill:var(--warn)}.f-neutral{fill:var(--faint)}.f-accent{fill:var(--accent)}
.hollow{fill:none;stroke:var(--line-strong)}
.limit{stroke:var(--muted);stroke-width:1.5;stroke-dasharray:3 2}
.tick-ring{fill:var(--surface)}.tick-mark{fill:var(--fg)}
.scale{position:relative;display:block;height:16px;margin-top:2px;font-size:10.5px;color:var(--faint)}
.tick{position:absolute;top:0;white-space:nowrap}
.tick.mid{transform:translateX(-50%)}.tick.end{transform:translateX(-100%)}
.tick.at{color:var(--muted)}.tick.at.end{padding-right:4px}
.cost{display:flex;flex-direction:column;gap:12px;margin-top:12px}
.cost-row{display:grid;gap:4px 16px;font-size:13px}
.cost-usd{font-weight:500}.cost-basis{font-size:12px;color:var(--muted)}
.cost-scale{margin-top:8px}
.ov-head{display:none;margin-top:12px;font-size:11.5px;font-weight:600;color:var(--muted)}
.ov{margin-top:8px}
.ov-row{display:grid;gap:8px 24px;padding:12px 0;font-size:13px}
.ov-row+.ov-row{border-top:1px solid var(--line)}
.ov-cell{display:grid;grid-template-columns:minmax(3rem,max-content) minmax(0,1fr);gap:8px}
.ov-label{font-size:11.5px;color:var(--muted)}
.cell-value{display:block;font-size:12.5px;min-width:0}
.cell-value .mark{vertical-align:-2px}
.term-bar{display:block;max-width:16rem;margin-top:6px}
.card header{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:12px 16px;border-bottom:1px solid var(--line)}
.level{font-size:12.5px}
.push{margin-left:auto}
.card-line{padding:10px 16px;font-size:12.5px;color:var(--muted)}
.card-line+table thead th{border-top:1px solid var(--line)}
.terms{table-layout:fixed}
.terms thead th:nth-child(1){width:22%}.terms thead th:nth-child(2){width:42%}
.terms thead th:nth-child(3){width:24%}.terms thead th:nth-child(4){width:12%}
.terms tbody th{font-weight:500}
.mark{display:inline-flex;align-items:center;gap:4px;white-space:nowrap}
.mark.short{font-weight:500;color:var(--bad-ink)}.mark.short .icon{color:var(--bad-ink)}
.figures{display:flex;flex-direction:column;gap:16px;margin-top:8px}
.figures dt{display:flex;align-items:center;gap:6px;font-size:12px;color:var(--muted)}
.figures dd{margin-top:4px;font-size:26px;line-height:1;font-weight:600;letter-spacing:-.02em}
.fail-head{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-size:12.5px}
.case-id{font-size:12px;word-break:break-all}.case-id.faint{font-size:11px}
.dots{display:inline-flex;align-items:center;gap:8px;font-size:12px}
.dots svg{display:block;overflow:visible}
.exchange{display:grid;gap:8px;margin-top:12px;font-size:13px;line-height:1.65}
.exchange>div{padding:8px 12px;border-radius:12px;background:var(--surface-2)}
.exchange dt{font-size:11.5px;font-weight:600;color:var(--muted)}
.exchange dd{white-space:pre-line}
.reading{margin-top:12px;font-size:13.5px;line-height:1.65}
.cards.two ul{display:flex;flex-direction:column;gap:4px;margin-top:4px;padding-left:20px;list-style:disc;font-size:13.5px;line-height:1.65}
.cards.two h4{margin-top:4px}.cards.two .none{font-size:13px}
.legend{display:flex;flex-wrap:wrap;align-items:center;gap:6px 16px;font-size:12px;color:var(--muted)}
.legend li{display:flex;align-items:center;gap:6px}
.swatch{width:16px;height:8px;border-radius:999px}
.b-pass{background:var(--ok)}.b-warn{background:var(--warn)}.b-fail{background:var(--bad)}
.swatch-tick{width:2px;height:14px;border-radius:999px;background:var(--fg)}
.task-rows{display:flex;flex-direction:column;gap:12px;margin-top:12px}
.task-row{display:grid;gap:6px 16px;font-size:13px}
.task-read{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px}
.task-read .num{font-size:12px;white-space:nowrap}
details{margin-top:12px;font-size:12.5px;color:var(--muted)}
summary{display:inline-block;padding:4px 6px;margin:-4px -6px;cursor:pointer;user-select:none;border-radius:6px}
summary::before{content:"";display:inline-block;margin-right:6px;border:4px solid transparent;border-left:6px solid currentColor;border-right:0;vertical-align:0}
details[open]>summary::before{transform:rotate(90deg)}
summary::-webkit-details-marker{display:none}
summary:hover{color:var(--fg)}
.cases{display:flex;flex-direction:column;gap:6px;margin-top:8px}
.cases>li{padding:8px 12px;border-radius:8px;background:var(--surface-2);color:var(--fg);line-height:1.65;break-inside:avoid}
.turns{counter-reset:turn;display:flex;flex-direction:column;gap:2px}
.turns li{counter-increment:turn;display:flex;gap:8px}
.turns li::before{content:counter(turn) ".";flex:none;color:var(--faint);font-variant-numeric:tabular-nums}
.badges{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:6px}
.assumptions{display:flex;flex-direction:column;gap:6px;max-width:48rem;font-size:13.5px;line-height:1.65}
.assumptions li{display:flex;align-items:flex-start;gap:8px}
.n-where{white-space:nowrap}
@media (min-width:640px){
.cost-row{grid-template-columns:11rem minmax(0,1fr) 4.5rem;align-items:center}
.cost-usd{text-align:right}.cost-basis{grid-column:2/4}
.cost-scale{margin-left:calc(11rem + 16px);margin-right:calc(4.5rem + 16px)}
.ov-head,.ov-row{grid-template-columns:13rem var(--columns)}
.ov-head{display:grid;gap:0 24px}
.ov-cell{display:block}.ov-label{display:none}
.task-row{grid-template-columns:11rem minmax(0,1fr) 18rem;align-items:center}}
@media (max-width:639.9px){
.page{padding:24px 16px 64px}
.card{padding:16px}
.stack,.stack tbody{display:block}
.stack thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.stack tr{display:grid;gap:4px 12px;padding:12px 16px;border-top:1px solid var(--line)}
.stack tbody tr:first-child{border-top:0}
.card-line+.stack tbody tr:first-child{border-top:1px solid var(--line)}
.stack tbody th,.stack tbody td{display:block;padding:0;border:0;width:auto}
.terms tr{grid-template-columns:minmax(0,1fr) auto}
.terms .t-holds{grid-column:2;grid-row:1}
.terms .t-found,.terms .t-bar{grid-column:1/3}
.terms .t-bar::before{content:attr(data-label) " ";font-size:11.5px}
.next tr{grid-template-columns:minmax(0,1fr) auto}
.next .n-what{grid-column:1/3}.next .n-status{justify-self:end}}
@media print{
:root{--canvas:#fff}
body{font-size:12px}
.page{max-width:none;padding:0}
.toc{display:none}.layout{display:block}
h2{break-after:avoid}h3{break-after:avoid}
.frame.scroll{overflow:visible}
details::details-content{content-visibility:visible;display:block}
summary::before{display:none}}
"""

# ---------------------------------------------------------------------- cli


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Render a model test report (JSON) as one self-contained HTML page."
    )
    parser.add_argument("report", type=Path, help="the report JSON file")
    parser.add_argument(
        "-o", "--out", type=Path, help="the HTML file to write (default: beside the report)"
    )
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.report.read_text(encoding="utf-8"))
        page = render(data)
    except (OSError, ValueError) as error:
        print(f"render_report: {args.report}: {error}", file=sys.stderr)
        return 2
    out = args.out or args.report.with_suffix(".html")
    out.write_text(page, encoding="utf-8")
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
