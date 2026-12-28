---
name: llm-api-deals
description: "Use when asked to find or re-check discounts, free credits, recurring free tiers, or cheap plans for public LLM APIs that AI coding agents can use, including scheduled runs of that search. Checks each offer against the provider's current official pages and reports at most 3-5 results. Not for choosing a model on quality alone or for changing provider settings."
---

# LLM API deals

Find public LLM APIs and plans that are worth using in an AI coding agent, as
of today in Korea (KST). A new provider or model is not a finding by itself.
Judge how much can be used for free, how long the offer lasts, how fast it is,
what limits it, and what it really costs.

**Main rule:** whether an offer stays fast and large enough for real work
matters more than that it is free or how big the advertised amount is.

Research only. Do not sign up, pay, call a provider's API, or change any
configuration without separate approval.

## What to look for

In this order:

1. Sign-up credit of at least $20-25.
2. Practical free API use that renews daily or monthly.
3. High-volume flat-rate or time-based plans at $30 a month or less.
4. Steep discounts, and new providers that are fast.
5. Known offers that grew, shrank, or ended.

Look for offers on the strongest open-weight models at the time of the run, from
any maker. On 2026-12-28 the user's list was DeepSeek V4.1 Flash 1214, GLM-5.3
Flash, and Qwen3.8 Max/Flash. Those names show the kind of model wanted; they
are not a fixed list and may be out of date. Include a closed model only when
both its performance and its offer are clearly good.

Prefer offers with:

- no card and no prepayment
- a context window of 128K or more
- native OpenAI Responses API and tool calling
- measured output of 150 tok/s or more
- a model ID the caller can choose directly

These are preferences, so report a miss instead of dropping the offer for it.
Two limits on how an offer is rated:

- A free allowance of 1M tokens a day or less is a supplement, not a main
  resource.
- A service that works only inside its own app is not a public API. Keep the
  two apart.

## How to work

1. Get the date with `TZ=Asia/Seoul date`.
2. Work out which open-weight models are strongest today for coding and agent
   work. Do not rely on memory or on the names in this file. Use recent
   independent benchmarks to compare them, and the makers' own pages to confirm
   the newest release and that its weights are published. Pick a short list and
   search for offers on it. If a provider serves only an older release, say
   which.
3. Read the earlier reports you can reach: this conversation, past sessions, or
   a file the user names. If there are none, say that repeats could not be
   ruled out.
4. Note which providers and plans the user already has, from what they said or
   from configuration you may read. Never read or print keys. If this is
   unknown, say so where the report compares against them.
5. Search for leads: TokenRouter, TokenPlans, Sinan Compute, ComputeUnion,
   GetCheapAI, LLMoney, Reddit, GitHub, and similar places.
6. Check every lead on the provider's current official pricing page, terms, and
   API documentation. A lead site is never the evidence for an offer.
7. Drop offers that have ended or could not be confirmed. Do not recommend them.

## What to verify

**Offer**
- Sign-up benefit, how often it renews, when it expires, and the minimum top-up.
- Card and identity checks, and whether someone in Korea can sign up.
- Which kind it is: cash-value credit, the provider's own points, free tokens,
  or a bonus that needs a top-up first.

**Limits**
- Quota per model; 5-hour, daily, and weekly caps; RPM, TPM, and concurrency.
- Renewal price and any fair-use clause.

**API**
- Exact model ID, context limit, and output limit.
- Chat Completions and Responses support, streaming, and tool calling.
- Whether Responses is native or a proxy that converts to another API.

**Speed**
- Keep the provider's own claims apart from independent measurements, and name
  the source of each.
- Time to first token, output tok/s, time to finish a whole task, and failure
  rate. Mark what nobody has measured as unknown.

**Operator**
- Who runs it, which upstream provider serves the model, and whether prompts are
  stored or used for training.

## Report

Write in the user's language. Start with the research date in KST, then give at
most 3-5 results that are worth the reader's time; fewer is fine. Leave out what
an earlier report already covered and add only what really changed.

For each result:

- provider and exact model ID, and whether the model is open-weight
- the offer and its real cost
- usage limits and expiry date
- access from Korea
- speed and API compatibility
- what it does better than the user's existing options
- links to the official sources
- what is confirmed, and what is not

End by sorting the results and the user's current options under three headings:

- **Try now**
- **Keep what you have**
- **Hold off on paying**

If there is nothing new worth reporting, answer a manual request briefly with
zero results. In a scheduled run, send no notification.
