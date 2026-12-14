---
name: adaptive-agent-ui
description: Use when designing, building or reviewing what the people using an adaptive agent see of it, an agent where a model decides what to read or do and code guarantees what must hold. Covers showing the agent's work (each tool call, its conditions, result and failure reason, collapsed by default), consent controls tied to the tool the model chose, saying plainly why a turn stopped, model-chosen views whose values code fills, what must never reach the screen, and diagnostics. Opinionated. Not for choosing a UI framework, styling a whole product, or the agent's internal loop.
---

# Adaptive agent UI

How an adaptive agent shows itself to the person using it. The model decides what to read and what to say; the
screen has to let that person see what was read, trust what is shown, and act on it, without exposing anything the
agent itself may not show.

**Works with `adaptive-agent-development-loop`**, which builds the agent and decides what code guarantees. This
skill decides what of that the user sees. It applies to any client: a web chat, a native app, a terminal.

## The principles

1. **Show the work, not only the answer.** Every tool call the agent made appears, in order, with what was asked,
   what came back and, when it failed, why. Collapsed by default, so the answer comes first.
2. **Code writes everything the screen states as fact.** Conditions, result summaries, failure reasons, counts in a
   table or a chart: code renders them from validated data. Model text is labelled as the model's.
3. **Nothing reaches the screen that the agent may not show.** The same masking that governs the answer governs
   every receipt, tooltip and note. A raw result row never does.
4. **A control exists because the model chose a tool that needs it.** A consent button appears when the model picked
   a read or action with a side effect, bound to that exact target; never because of the request's wording.
5. **A stop is explained, not hidden.** When a turn ends without an answer, say what was understood or tried, which
   part stopped, the confirmed reason, and a useful next step.

## Showing the work

One group per turn, one row per tool call, the way coding agents show their tool calls.

| Part | Collapsed | Opened |
|---|---|---|
| Group header | "Work · 14 s · 13 reads"; folds once the answer arrives | — |
| Row | Label, conditions, outcome, time | Conditions as labelled values; result summary or failure reason; the model's note beside the call |
| Hover (pointer) | One line: the result summary, or the failure reason | — |
| Focus (keyboard) | The same line, shown and read as the row's description | — |
| Touch | Tapping opens the row; nothing is available only on hover | — |
| Diagnostics mode only | — | The raw tool name and arguments, for engineers |

Rules:

- **Conditions** come from the request after code validated it, in the user's words: dates, filters, page.
- **The result summary** is written by code from counts, dates and coverage. Never a row, never a free-text field
  copied from a record.
- **A failure reason** is a fixed sentence per cause, from the code that refused or saw the failure ("only 31 days
  per read", "no permission", "the backend did not answer"). A denial never reveals what exists behind it.
- **A call waiting for consent** shows its conditions and "waiting for consent · not read", never a result.
- **The model's note** (what it wrote beside the call) is labelled as the model's, masked, short, and shown only
  when the row is opened.
- **Time per call** is shown; slow calls are worth seeing.
- **One implementation:** the same code-written receipt feeds the screen, the test recordings and the reports. If a
  test harness already summarises calls, move that into the agent rather than keeping two.

## Consent and other controls

- A control is bound by code to an exact target and expires with the conversation state that issued it. The model
  may ask for one; it never fabricates one, and code never adds one the model did not ask for.
- An answer that mentions a control that does not exist is corrected or stopped before it reaches the user.
- The control's label is written by code from its target, so it stays correct even when the model's prose drifts.

## Views the model chooses

- The model may choose to show a table, a chart or a card; code fills every value from verified data. If a value
  cannot be verified, the view is not drawn.
- Rich views degrade: a client that cannot draw one gets the same facts as text. Analysis never depends on the
  renderer.

## Stops and failures

- Distinguish, in plain words: refused (no permission), failed (an error), empty (nothing in that range), stopped at
  a limit (time, rounds), not supported (no tool for it).
- Name the part that stopped. Do not suggest retrying a permanent gap. Do not forward raw upstream errors.

## What never reaches the screen

- Credentials, tokens, raw exceptions, internal labels, the agent's private reasoning.
- Names or identifiers the conversation's data level hides, in any field: answer, receipt, tooltip, note, view.
- Raw tool arguments, outside diagnostics mode.

## Review checklist

- Every tool call of a turn is visible, in order, with an outcome and, for failures, a reason.
- Hover content is also available by keyboard focus and touch.
- A canary test shows no hidden name in any field a client renders, at every data level.
- Each control on screen traces to a tool the model chose, bound to one target.
- A stopped turn says what stopped and why, in the user's language.
- Diagnostics are off by default for real users.
