# Adapting the harness to the model

Read this when the agent will run on more than one model (a frontier model to find what is possible, smaller or
local models for what can ship), when a fix for one model's mistake is about to be added, or when someone asks how
much freedom a model should have. It applies within the skill's scope: an agent whose tools read and present.

## The idea

The harness helps the model judge; it does not judge for it. When a model chooses poorly, ask first whether it
judged badly or whether the harness failed to give it what it needed to judge well: the two have different fixes.

A limit added because one model chose poorly stays in place for every model after it, and may keep the harness
deciding what a stronger model could now decide. Call this cognitive debt, and treat it as a risk to measure, not a
certainty: some help costs a stronger model nothing, some steers it away from a better route, and all of it costs
context, latency and money.

Behaviour can be made stiffer or richer along independent dimensions: by model, and by environment (a closed
network, a local model, what the client can render). Keep them separate. A client that cannot render rich views
should not lose analysis, and a stronger model can still need help on one job. What every configuration shares is
the set of guarantees.

## Four questions for every piece of harness

For each piece the model meets (a prompt rule, a tool-description sentence, a note added to a tool result, a check
on the answer, a correction round, a budget), record the answers. A piece can answer several.

| Question | What it identifies | Same for every model? |
|---|---|---|
| What must hold, and what enforces it? | A **guarantee**: identity, current grants for each new action, consent bound to an exact target, what data reaches the model, no mutation tools, budgets, distinct denied/failed/empty states, code-written facts that must be true | Always |
| Which product principle does it state? | A **principle**: lead with the answer, leave judgement about people to the user, the product's conventions | Always, even where nothing checks it |
| Which choice does it leave to the model? | **Judgement**: what to read, how much to say, how to present it | Left to the model |
| Which help does it add, for which failure? | A **compensation**: a hint in a result, a sentence steering a route, a correction round, a budget reminder | A candidate to measure, not a switch |

- **Mixed pieces are normal.** A verified subtotal often travels with a suggestion for the next lookup; a correction
  round often ends in an honest stop. Name the protected part and the separable part.
- **Whether a piece may differ by model is a separate field, false by default.** Labelling something help does not
  make it optional.
- **Record at the moment of adding:** the failure it addresses, the invariant it shares, and its test. Months later
  nobody remembers which hint was a crutch.

## What may differ by model

Apply the same-state test. Hold everything constant (the request, grants, language, history, tool results, draft,
remaining budget, recovery stage) and change only the model. If the system text, tool descriptions, result notes or
correction text come out different, the models get different prompts, even when every word comes from one file.
Whether that is allowed is the owner's decision, not a configuration detail. Compare the effective messages, not
the templates.

Settings that change no text the model is sent are a different matter: the data it may see, its step and time
budgets, how many attempts a shared check may use, and choosing an existing fixed path before a turn runs for a
task the model is not trusted with (never as a fallback after a failed turn).

## A capability registry

Keep what each model can be trusted with as data the release can check, not only as a research document. One entry
per model as served, bound to what was measured: the model's immutable identity (version or weights, quantization,
reasoning setting), the endpoint, the step, time and output budgets, the agent version, and the rule and suite.

- If the product has ordered levels of access, a model needs its own current qualification at every level a
  deployment lets users choose, up to the highest. Never infer one level's qualification from another's.
- A fault of the product's own found at a level blocks that level for every model until fixed.
- A model's eligibility grants no deployment, site or user any extra access; disclosure stays the customer's choice.
- Measure per product task, not per abstract skill. "Can rebuild a record's full history without side effects"
  decides a feature; "multi-step reasoning 0.7" does not.

Start with an offline release check that refuses a configuration the kept evidence does not cover. Enforce at
startup only once the release ships a trusted, signed authorization file, never the raw results.

## Loosen only on evidence

Comparing models on one harness says what each model does there, not what each piece of the harness buys. To change
the harness for a model, vary one thing: the same model with and without the change, everything else fixed, then a
second model on both. Declare in advance the target failures, control cases it should not affect, repeats, quality
margin, and the cost in extra reads, latency and tokens. A targeted sample can reject a change; it cannot qualify a
configuration. Release still needs the full qualifying evidence.

## Building from what models can do

A frontier model, within the tools, context and cases it is given, shows what the product could offer; measured
deployments show what it can offer reliably. Build the product from what is found as well as from what was
specified first, and keep the harness able to discover, measure and safely turn a new capability into a feature,
not only to patch what a model lacks.
