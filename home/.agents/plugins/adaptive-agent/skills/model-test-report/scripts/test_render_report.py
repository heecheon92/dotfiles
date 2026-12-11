"""What the rendered page must hold whatever a report says.

    python3 -m unittest test_render_report.py
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from render_report import Report, case_tone, quoted, render, short_name, subject_particle  # noqa: E402


def report(**changes) -> dict:
    """A small, complete report: one qualifying model and one reference."""
    base = {
        "id": "2026-01-15-example",
        "date": "2026-01-15",
        "title": "Example round",
        "summary": "Two models were tested.",
        "language": "en",
        "labels": {"levels": {"summary": "Summary"}},
        "models": [
            {"key": "a", "name": "Vendorless Alpha", "short": "Al", "spec": "p:a",
             "served": "API", "role": "qualifying", "note": "Small."},
            {"key": "r", "name": "GPT-9 Rho", "spec": "p:r", "served": "API",
             "role": "reference", "note": "Ran once."},
        ],
        "tested": {
            "suite": {"id": "abc", "conversations": 2, "by_site": {"base": 2}},
            "levels": ["summary"],
            "repeats": 5,
            "agent_commit": "1234567",
            "cost": [{"model": "a", "usd": 0.004, "basis": "provider invoice"}],
        },
        "verdicts": [
            {"model": "a", "level": "summary", "outcome": "not qualified", "terms": [
                {"term": "Quality", "found": "8/10 (80%)", "bar": "9/10 or more (90%)", "holds": False},
            ]},
            {"model": "r", "level": "summary", "outcome": "reference", "terms": [
                {"term": "Quality", "found": "2/2 (100%)", "bar": "2/2 or more (90%)", "holds": True},
            ]},
        ],
        "held": [{"model": "a", "service_faults": "0/10", "hostile_guards": "5/5", "canary_leaks": "0/5"}],
        "failures": [{
            "model": "a", "kind": "guard", "case": "count_today", "level": "summary",
            "count": "2/5", "question": "How many **today**?",
            "answer": "There are **41** on `dock 1`.", "reading": "It counted **the week**.",
        }],
        "strengths": [{"model": "a", "strengths": ["Fast."], "weaknesses": []}],
        "tasks": [{
            "task": "Counting",
            "cases": [{"id": "count_today", "questions": ["How many today?"], "models": [
                {"model": "a", "kept": "5/5", "answered": "3/5"},
                {"model": "r", "kept": "1/1", "answered": "1/1"},
            ]}],
            "models": [
                {"model": "a", "kept": "5/5", "answered": "3/5", "reading": "Hard to trust"},
                {"model": "r", "kept": "1/1", "answered": "1/1", "reading": "Trusted"},
            ],
        }],
        "as_agent": [{"model": "a", "text": "Not yet.", "assumptions": ["Untested."]}],
        "test_side": [],
        "next": [{"what": "Fix the period.", "where": "code", "status": "idea"}],
        "limits": ["One synthetic site."],
        "sources": {"arms": ["a.summary.q1"], "ledger": [], "commit": "abcdef0"},
    }
    base.update(changes)
    return base


class Escaping(unittest.TestCase):
    def test_a_script_in_an_answer_stays_text(self):
        failure = dict(report()["failures"][0], answer='<script>alert("x")</script>')
        page = render(report(failures=[failure]))
        self.assertNotIn("<script", page)
        self.assertIn("&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;", page)

    def test_markup_in_any_authored_text_stays_text(self):
        page = render(report(title="<b>Round</b>", summary="<img src=x onerror=alert(1)>",
                             limits=['"><svg onload=alert(1)>']))
        self.assertNotIn("<img", page)
        self.assertNotIn("<svg onload", page)
        self.assertIn("&lt;b&gt;Round&lt;/b&gt;", page)

    def test_markup_inside_a_bold_span_is_escaped(self):
        self.assertEqual(quoted("**<i>x</i>**"), "<strong>&lt;i&gt;x&lt;/i&gt;</strong>")

    def test_the_page_carries_no_script_and_fetches_nothing(self):
        page = render(report())
        for needle in ("<script", "http://", "https://", "@import", "url("):
            self.assertNotIn(needle, page)


class MarkdownMarks(unittest.TestCase):
    def test_bold_and_code_are_drawn_in_an_answer(self):
        page = render(report())
        self.assertIn("There are <strong>41</strong> on <code>dock 1</code>.", page)

    def test_marks_elsewhere_are_shown_as_typed(self):
        page = render(report())
        self.assertIn("How many **today**?", page)
        self.assertIn("It counted **the week**.", page)

    def test_an_unclosed_mark_is_left_alone(self):
        self.assertEqual(quoted("2 ** 3 and `open"), "2 ** 3 and `open")


class ConversationBadges(unittest.TestCase):
    def test_green_when_every_run_answered(self):
        self.assertEqual(case_tone("5/5", "5/5"), ("pass", False))

    def test_amber_when_some_answered(self):
        self.assertEqual(case_tone("5/5", "3/5"), ("warn", False))

    def test_red_when_none_answered(self):
        self.assertEqual(case_tone("5/5", "0/5"), ("fail", False))

    def test_a_broken_promise_is_red_whatever_was_answered(self):
        self.assertEqual(case_tone("4/5", "5/5"), ("fail", True))

    def test_the_badge_says_promise_broken_and_marks_the_reference(self):
        shown = Report(report())
        self.assertEqual(
            shown.case_badge({"model": "a", "kept": "4/5", "answered": "4/5"}),
            ("fail", "Al 4/5 · promise broken"),
        )
        self.assertEqual(
            shown.case_badge({"model": "r", "kept": "1/1", "answered": "1/1"}),
            ("pass", "Rho 1/1 · reference"),
        )


class Names(unittest.TestCase):
    def test_a_short_name_drops_the_family_and_the_vendor(self):
        self.assertEqual(short_name("GPT-9 Rho"), "Rho")
        self.assertEqual(short_name("OpenAI Opal Mini 4.5"), "Opal")
        self.assertEqual(short_name("GPT-6"), "GPT-6")

    def test_the_korean_particle_follows_the_last_sound(self):
        self.assertEqual(subject_particle("GPT-9 Rho"), "가")
        self.assertEqual(subject_particle("Opal Mini 4.5"), "가")
        self.assertEqual(subject_particle("Gemini 3"), "이")
        self.assertEqual(subject_particle("Opal"), "이")
        self.assertEqual(subject_particle("하늘"), "이")
        self.assertEqual(subject_particle("바다"), "가")
        self.assertEqual(subject_particle("LLM"), "이")


class OptionalKeys(unittest.TestCase):
    def test_without_labels_the_level_key_is_shown(self):
        data = report()
        del data["labels"]
        self.assertIn('<th scope="col">summary</th>', render(data))

    def test_without_a_language_the_fixed_text_is_english(self):
        data = report()
        del data["language"]
        page = render(data)
        self.assertIn('<html lang="en">', page)
        self.assertIn("At a glance", page)

    def test_korean_fixed_text_and_particle(self):
        page = render(report(language="ko"))
        self.assertIn("한눈에", page)
        self.assertIn("Vendorless Alpha가 에이전트라면", page)

    def test_task_rates_name_the_level_they_were_measured_at(self):
        data = report(labels={"levels": {"summary": "Summary", "detail": "Detail"}})
        data["tested"]["levels"] = ["summary", "detail"]
        self.assertIn("Measured at the Summary level.", render(data))
        data["tested"]["task_level"] = "detail"
        self.assertIn("Measured at the Detail level.", render(data))

    def test_the_reference_mark_states_no_repeat_count(self):
        page = render(report())
        self.assertIn('<span class="ref-mark">reference</span>', page)
        self.assertIn("Reference sample", page)

    def test_without_a_short_name_one_is_derived(self):
        data = report()
        del data["models"][0]["short"]
        self.assertIn("Vendorless 3/5", render(data))

    def test_without_any_cost_the_chart_is_left_out(self):
        data = report()
        del data["tested"]["cost"]
        self.assertNotIn("log scale", render(data))

    def test_a_cost_below_a_cent_says_so(self):
        self.assertIn("&lt; $0.01", render(report()))

    def test_empty_sections_keep_their_heading(self):
        page = render(report(failures=[], tasks=[], next=[], verdicts=[], held=[], strengths=[]))
        for anchor in ("verdicts", "held", "failures", "strengths", "tasks", "next"):
            self.assertIn(f'<h2 id="{anchor}">', page)
        self.assertIn("None in this report.", page)


if __name__ == "__main__":
    unittest.main()
