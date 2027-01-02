# Browser preference

In OMP, read the shared browser preference's skill at `skill://ego-browser`.

# Image model selection

Both models cost the same per token on the OpenAI API key; choose by the need
and pass the full selector as `model` on every image request. An explicit user
choice wins.

- **Sunburst** (`openai/gpt-image-2.6-sunburst`, the default): final images,
  infographics, dense text or layout, and edits where everything else must stay
  the same.
- **Flare** (`openai/gpt-image-2.6-flare`): first drafts, several variations,
  thumbnails, simple backgrounds, or when the user wants it quickly.
- Quality, not the model, sets the price. Use `quality: "low"` for drafts (in
  `media.image`, inside `extra`) and higher only for the final image.
- Say which model made the image. If one fails, report it instead of silently
  switching to the other or to another provider.

# Commit helper output

The eval `commit` helper prints its result after every call, which can fill the
context with the same file list or a whole diff.

- When calling `take`, `drop` or `only` several times, pass `silent=True` to each
  (`{silent: true}` in JavaScript) and print the draft once before committing
  (`print(d)`).
- To see only part of a large file's changes, call `show(path, silent=True)` and
  print just that part. Slicing the result without `silent=True` still prints
  everything.

# Autonomous subagent model selection

These instructions govern the main OMP agent's delegation choices, not the model
for its own conversation. Keep the shared AGENTS.md harness-neutral.

## Authority and boundaries

- Choose autonomously within the effective per-call model grants and allowlist;
  an explicit user choice takes precedence. Project restrictions still apply.
- Select the agent for its instructions, tools, and read/write scope first. A
  model override does not turn a read-only agent into an implementation worker.
- Respect task.agentModelOverrides; never pass an explicit model for an agent
  with such an override. Keep scout and sonic on their configured Luna routes.
- If an overlay, project, or runtime policy excludes a preferred model or turns
  per-call selection off, use normal configured routing and disclose the limit.
  Never edit settings to expand permission as part of an assignment.

## Task workspaces

- Share the checkout for reads and independent edits. In Git repositories,
  use `isolated: true` when available for competing implementations or
  overlapping edits that cannot be split safely. If isolation is unavailable,
  serialize conflicting edits instead.
- Isolated patches are not auto-applied. Review the results, integrate only
  the chosen changes into the parent checkout, then verify them there.
- After each isolated batch, check `omp worktree list` and
  `omp worktree clear --dry-run`. If workspaces remain, report their status
  and disk usage (`du -sh` on the relevant paths), including any recovery
  artifacts. Never clear workspaces without explicit user approval.

## Selection policy

- **Documentation:** use docs-writer for substantial documentation writing or
  revision, including decision handoffs and audience-focused explanations.
  Dispatch by agent name without a per-call model override so its `@docs` role
  remains authoritative. This specialist route takes precedence over the general
  model preferences below. For mixed code/documentation work, give the writer
  verified implementation facts and scope; do not ask it to invent product
  decisions or implement code. Explicit user model choices still take precedence.
- **UI/UX:** two specialists cover work whose main outcome is how a product
  looks, reads, or is used, on web, native, or terminal surfaces. Pick by the
  kind of work and dispatch by agent name without `model`: each agent's own
  definition sets its model order and effort. Pass `model` for one of them only
  when the user names a model for that dispatch.
  - `ui-ux-specialist` for research, planning flows and states, and reviewing
    an added feature or screen. It does not change product code. Fable high,
    then Opus xhigh.
  - `ui-ux-implementer` for building and polishing UI in code. Opus high,
    then Fable medium, Astra medium, Sol high.
  This route takes precedence over the general model preferences below,
  including the normal `task` route for interface work. Pass the product
  decisions the user has already made, and give the implementer the plan or
  review findings when there are any.
  A UI/UX review goes to `ui-ux-specialist`, not to `reviewer`: `reviewer` judges
  whether code is correct, the specialist judges whether people can use the
  result without thinking twice. Pass any UX requirements or design reference
  the product has; without one it reviews for intuitiveness. Use both agents
  when a change needs both judgements.

- **Astra (task):** use the normal `task` route (`@task`, GPT-6.3 Astra medium) for
  general implementation and debugging. The user chose Astra here deliberately and
  may return this role to Sol later. Omit `model` unless the assignment has a
  concrete reason to use another model.
- **Sol elsewhere:** an explicit Sol selection uses `openai-codex/gpt-6.2-sol:high`,
  for implementation when task-specific evidence favors it.
- **Opus (plan):** use `@plan` (Opus xhigh) for planning. The `plan` role is not a
  bundled agent named `planner`; for a planning assignment delegated to `task`,
  explicitly select `anthropic/claude-opus-5-6:xhigh`.
- **Bounded implementation:** dispatch `fast-task` without a model override by default.
  Its `@fast_task` primary is Opus high (`anthropic/claude-opus-5-6:high`). Sol
  held this role while the Codex account offered Ultrafast for it; the
  model-service-tier hook is disabled until that access returns.
- **Opus elsewhere:** an explicit Opus selection uses
  `anthropic/claude-opus-5-6:high`, for a coding assignment or independent second
  approach when task-specific evidence favors it.
- **Astra (review):** use the normal `reviewer` route (`@slow`, Astra xhigh) for
  code review. Omit `model` for that default; an explicit selection uses
  `openai-codex/gpt-6.3-astra:xhigh`. The reviewer's read-only scope still applies.
  It runs at xhigh even under a high main session.
- **Astra elsewhere:** outside `task` and review, use `openai-codex/gpt-6.3-astra:medium`
  only as an explicit selection when task-specific evidence favors it; it draws
  heavily on the Codex subscription. Do not automatically replace the Opus/Fable
  defaults of other agents.
- **Deploy DeepSeek:** retain for explicit user requests, concrete task-specific
  reasons, and lower-priority automatic fallbacks, not as the default implementation
  or review route. Use `deploy/deepseek-ai/deepseek-v4.1-flash-1214:high` unless the
  assignment justifies another supported effort.
- **Terra:** retain for visual reasoning and computer-use assignments when the
  user requests it or task-specific evidence favors it. An explicit override uses
  `openai-codex/gpt-6.1-terra:high`; do not select it merely to promise speed.
- **Daybreak:** `openai-codex/gpt-6.1-sol:max` (the `daybreak` role) is the Codex
  model with the `daybreak_blue` cyber access program. No agent definition is
  wired to it; select it per call when a security assignment needs that
  access, such as vulnerability research, exploit or malware analysis, binary
  reverse engineering, or security testing the standard models decline, or
  when the user asks for it. Do not use it for ordinary coding, review, or
  planning, and do not move it to a newer GPT version without confirming that
  model offers `daybreak_blue`. `security-reviewer` is pinned to the ordered
  list `@mythos, @daybreak, @advisor` and takes no per-call model: dispatch
  it by name, or use `task` or another unpinned agent for a per-call
  choice. OpenAI may use Daybreak session content to improve its models.
- **Mythos:** `anthropic/claude-mythos-5-2:high` (the `mythos` role) is the
  Anthropic model with loosened restrictions for security work, available
  through the user's approved access. Like Daybreak, no agent definition is
  wired to it; select it per call for the same kind of security assignment,
  or when the user asks for it, and not for ordinary coding, review, or
  planning. When either would fit, prefer Mythos over Daybreak; use Daybreak
  when the user asks for it or Mythos is unavailable or declines, and name the
  substitution. Use the exact `-5-2` id: the plain
  `claude-mythos-5` id is not served.
- **Luna:** preserve scout for read-only exploration and sonic for strictly
  mechanical work. Do not replace these specialists with expensive general
  workers merely because per-call overrides are available.
- When uncertain, use the selected agent's configured default rather than
  overriding its model. Always include an effort suffix in an explicit selection;
  respect and disclose a lower `task.maxEffort` ceiling instead of raising it.
  The user turned OMP's parent effort cap off (`task.capEffortAtParent: false`),
  so a subagent runs at its own configured level or suffix, even above the main
  session's. Use xhigh or max only where the assignment needs it.
  File count and diff size alone do not measure reasoning difficulty.

## Explain and verify

Before substantial delegation, state one short model/agent choice and the
assignment-specific reason. Do not ask for permission on every dispatch or
present internal reasoning traces. Worker claims require appropriate verification
regardless of model; speed and low cost never justify skipping checks.

Explicit per-call selection pins the main worker model: normal cross-model
fallback and prewalk do not apply. If a pinned worker is unavailable, report the
failure. A new attempt on another approved model may be selected under this
policy, but name the substitution; never present it as the originally requested
model. If the user required a specific model, ask before substituting it.

## Evidence basis

These defaults express the user's preferred division of work, not a universal
benchmark ranking or a measured latency guarantee. Vendor capability claims
and catalog metadata do not prove which model performs best on this repository.
Luna retains its established specialist roles. Reassess alternatives from actual
task outcomes rather than changing the default on speculative performance claims.

Catalog prices are route-specific estimates, not measured task cost or the user's
Codex subscription bill. Do not copy price or benchmark tables into dispatch
instructions. Reassess choices from observed correctness and end-to-end task
completion, not token-generation speed alone.
