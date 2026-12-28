# Agent skills

Portable, reviewed agent skills maintained in this dotfiles repository. Sources
are grouped by ownership and upstream collection; each leaf skill directory is
self-contained and can be installed without the rest of the dotfiles configuration.
Curated upstream skills retain their source metadata in `home/skills-lock.json`.

```text
home/.agents/skills/
├── README.md
├── handmade/
│   ├── <skill>/
│   └── nextjs-react/
│       ├── frontend-patterns/
│       └── react-ui-ux/
└── external/
    ├── cathrynlavery/diagram-design/
    ├── cloudai-x/<skill>/
    ├── jakubkrehel/<skill>/
    ├── emilkowalski/<skill>/
    └── github-awesome-copilot/create-readme/
```

Home Manager links only selected leaf skills to the unchanged flat destination
`~/.agents/skills/<skill>`. Do not link the category directories into that runtime
root: OMP's normal discovery expects immediate skill children, not this nested
source layout. Moving a selected source directory requires updating its path in
`home.nix` and rebuilding to retarget the managed link; until then, the old link
can be broken. Do not add aliases at the old repository paths to hide a pending
activation.

## Default installation policy

Dotfiles is the source registry; the `selectedAgentSkills` map in
[`home.nix`](../../../home.nix) is the explicit default installation allowlist.
Each entry maps a flat runtime skill name to its relative grouped source path.
The eleven defaults are:

- `chatgpt-review` → `handmade/chatgpt-review`
- `lantern` → `handmade/lantern`
- `integration-review` → `handmade/integration-review`
- `documentation-lifecycle` → `handmade/documentation-lifecycle`
- `omp-update` → `handmade/omp-update`
- `tern-update` → `handmade/tern-update`
- `mermaid` → `handmade/mermaid`
- `termaid` → `handmade/termaid`
- `stepwise-explainer` → `handmade/stepwise-explainer`
- `llm-api-deals` → `handmade/llm-api-deals`
- `create-readme` → `external/github-awesome-copilot/create-readme`

The remaining 152 skills stay available in this registry for deliberate standalone
or project installation, but are not globally linked by Home Manager. Adding a
source to the registry does not install it automatically, even after a rebuild.
To change the default set, add or remove entries in `selectedAgentSkills`, then
run the normal `./rebuild.sh` from the repository root and restart skill-aware
agents if needed to refresh discovery.

Deselection removes only the previously Home Manager-managed runtime link on
activation; it does not delete the source directory from dotfiles. Machine-local,
project-local, and plugin-provided skills are outside this allowlist and remain
unaffected. The standalone Skills CLI keeps separate machine-local installer state
at `~/.agents/.skill-lock.json`; remove a skill it installed globally with
`npx --yes skills@1.7.0 remove --global <name>`. Dotfiles activation neither reads
nor rewrites that lock, so it cannot reintroduce a removed standalone skill.

## Skill ownership and sources

This is the human-maintained source registry for the skills checked into this
repository, not an inventory of every skill installed on a machine. The lists
below cover all 163 registered skills: 13 handmade and 150 externally imported.

### Handmade skills

These skills are authored and maintained here. Edit their checked-in directories;
do not replace them through a marketplace update. References to external tools
or documentation inside a handmade skill are not its installation source.

- [`chatgpt-review`](./handmade/chatgpt-review/SKILL.md)
- [`lantern`](./handmade/lantern/SKILL.md)
- [`integration-review`](./handmade/integration-review/SKILL.md)
- [`mermaid`](./handmade/mermaid/SKILL.md)
- [`omp-update`](./handmade/omp-update/SKILL.md)
- [`tern-update`](./handmade/tern-update/SKILL.md)
- [`termaid`](./handmade/termaid/SKILL.md)
- [`documentation-lifecycle`](./handmade/documentation-lifecycle/SKILL.md)
- [`stepwise-explainer`](./handmade/stepwise-explainer/SKILL.md)
- [`commit-message`](./handmade/commit-message/SKILL.md)
- [`llm-api-deals`](./handmade/llm-api-deals/SKILL.md)
- [`frontend-patterns`](./handmade/nextjs-react/frontend-patterns/SKILL.md)
- [`react-ui-ux`](./handmade/nextjs-react/react-ui-ux/SKILL.md)

The `handmade/nextjs-react/` pair contains personal, opinionated patterns developed
across projects. Dotfiles owns these copies; they are not marketplace imports and
are intentionally excluded from `home/skills-lock.json`. Maintain them here and
adopt changes into individual projects deliberately.

### Externally imported skills

| Skills | Upstream source | Import record | Update procedure |
| --- | --- | --- | --- |
| [Jakub Krehel's 17 skills](#jakub-krehels-interface-skills) | [`jakubkrehel/skills`](https://github.com/jakubkrehel/skills), `skills/<name>/` | Commit-pinned entries in `home/skills-lock.json` | [Stage the collection](#jakub-krehel), then [review and apply](#review-and-apply-the-staged-import) |
| [Emil Kowalski's 23 skills](#emil-kowalskis-design-and-animation-skills) | [`emilkowalski/skills`](https://github.com/emilkowalski/skills), `skills/<name>/`; linked from [the author's skill page](https://emilkowal.ski/skill) | Commit-pinned entries in `home/skills-lock.json` | [Stage the collection](#emil-kowalski), then [review and apply](#review-and-apply-the-staged-import) |
| [CloudAI-X's 13 Three.js skills](#cloudai-x-threejs-skills) | [`CloudAI-X/threejs-skills`](https://github.com/CloudAI-X/threejs-skills), `skills/<name>/` | Commit-pinned entries in `home/skills-lock.json` | [Stage the collection](#cloudai-x), then [review and apply](#review-and-apply-the-staged-import) |
| [arjun988's 95 Blender skills](#arjun988-blender-skills) | [`arjun988/blender-skills`](https://github.com/arjun988/blender-skills), `.claude/skills/<name>/` | Commit-pinned entries in `home/skills-lock.json`, except the locally fixed `blender-director` | [Stage the collection](#arjun988), then [review and apply](#review-and-apply-the-staged-import) |
| [`diagram-design`](#diagram-design) | [`cathrynlavery/diagram-design`](https://github.com/cathrynlavery/diagram-design), `skills/diagram-design/` | Commit-pinned entry in `home/skills-lock.json` | [Stage this skill only](#cathryn-lavery), then [review and apply](#review-and-apply-the-staged-import) |
| [`create-readme`](#create-readme) | [`github/awesome-copilot`](https://github.com/github/awesome-copilot) | Source, path, and content hash in `home/skills-lock.json`; no commit recorded | [Update this skill only](#create-readme) |

The collection sections enumerate their individual skills and imported commits.
[`home/skills-lock.json`](../../skills-lock.json) is installer-managed provenance
for external imports, not a list of handmade skills. Preserve the recorded
repository, skill path, revision when present, and content hash; let the supported
installer update it rather than editing generated hashes by hand.

### Update rules

- Read the upstream changes and installation guidance before updating. A pinned
  revision is the installed baseline, not a command to track the latest version.
- Import only the intended external skill or collection into a temporary staging
  directory, then replace its reviewed source directories as described below.
  Skills CLI installs flat paths and cannot maintain this grouped layout directly.
  Do not run it in `home/` or against live Home Manager links.
- Keep upstream skill files, companion resources, and invocation metadata
  together. Preserve redistribution licenses as described below. If a local
  adaptation becomes necessary, document it here before a later update replaces it.
- When adding or removing a registered skill, reconcile this registry, the
  detailed catalog, and generated lockfile where applicable. Change
  `selectedAgentSkills` in `home.nix` only when deliberately changing the default
  installation set or a selected source path. Inspect the diff and verify
  discovery when activating changed links.

## Install with an agent

Ask a skill-aware coding agent to install the selected directory from GitHub.
For example:

```text
Install the `documentation-lifecycle` skill from GitHub repository
`heecheon92/dotfiles`, path
`home/.agents/skills/handmade/documentation-lifecycle`.
```

Use the full grouped source path for the selected skill. The agent should
use its supported skill installer and report the installed destination. Start a
new agent turn or session if the harness discovers skills only at startup.

## Install with the Codex bundled installer

Run one command per skill:

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo heecheon92/dotfiles \
  --path home/.agents/skills/handmade/documentation-lifecycle
```

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo heecheon92/dotfiles \
  --path home/.agents/skills/handmade/lantern
```

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo heecheon92/dotfiles \
  --path home/.agents/skills/handmade/chatgpt-review
```

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo heecheon92/dotfiles \
  --path home/.agents/skills/handmade/omp-update
```

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo heecheon92/dotfiles \
  --path home/.agents/skills/handmade/tern-update
```

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo heecheon92/dotfiles \
  --path home/.agents/skills/external/github-awesome-copilot/create-readme
```

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo heecheon92/dotfiles \
  --path home/.agents/skills/handmade/termaid
```

## Available skills

### tern-update

Briefs users on noteworthy Tern features and workflows, even when no settings
changes are needed, and assesses local settings separately from installation.
Its shared checkpoint records completed release review, not the installed or running app.
An update uses the verified installation owner; restarting the app or daemon,
updating OMP or plugins, and Git publication require separate authority.

```text
$tern-update
```

See the [guide](./handmade/tern-update/README.md) and
[workflow](./handmade/tern-update/SKILL.md).

### Personal Next.js and React patterns

- **`frontend-patterns`** provides conditional implementation patterns for locale
  routing, authentication, forms, queries, mutations, dates, and uploads. It adapts
  to the target project's contracts rather than importing product requirements.
- **`react-ui-ux`** defines responsive initial paint, stable async boundaries,
  skeletons, overlays, server-state freshness, draft protection, and accessibility.

Neither skill is in the default installation allowlist. Install both leaf
directories from `handmade/nextjs-react/` deliberately when using them together.
Their installed names remain `frontend-patterns` and `react-ui-ux`;
`nextjs-react` is an organizational directory, not another skill.

```text
Use frontend-patterns and react-ui-ux to implement this Next.js settings screen
using the project's existing API, authorization, localization, and design rules.
```

Read the [frontend-patterns guide](./handmade/nextjs-react/frontend-patterns/README.md)
and [react-ui-ux guide](./handmade/nextjs-react/react-ui-ux/README.md) for scope and
examples. These skills do not require other marketplace skills to be installed.

### commit-message

Guides the content of a git commit message so the history can be read later as
a record of what changed and why. The subject states the behavior change; the
body records the problem, the reason, numbers, decisions, and unfinished or
unverified state. A reason, number, or test result is written only when the
session established it; otherwise the agent asks once or leaves it out. Format,
staging, and permission to commit stay with the target repository's own
convention or commit skill, so it can sit beside one.

The guidance adapts Git's
[`SubmittingPatches`](https://git-scm.com/docs/SubmittingPatches), the Linux
kernel's [patch description rules](https://www.kernel.org/doc/html/latest/process/submitting-patches.html#describe-your-changes),
Google's [CL description guide](https://google.github.io/eng-practices/review/developer/cl-descriptions.html),
Go's [commit message conventions](https://go.dev/wiki/CommitMessage), and
[Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
(read 2026-12-08). The rule against unstated reasons and the status-report check
are local additions.

It is not in the default installation allowlist. Install it per project, from
the project root:

```bash
npx --yes skills@1.7.0 add heecheon92/dotfiles --skill commit-message
```

This adds `.agents/skills/commit-message`, the harness links, and a
`skills-lock.json` entry to that project. Prefer the GitHub source in shared
repositories: installing from a local checkout records a machine-specific path
in the lockfile.

```text
Use commit-message to write the message for the staged changes.
```

### llm-api-deals

Searches for free credits, recurring free tiers, and cheap plans on public LLM
APIs that are useful in AI coding agents. Every offer is checked against the
provider's own pricing, terms, and API pages, and the report holds at most 3-5
results sorted into try now, keep what you have, or hold off on paying. It only
researches: signing up, paying, calling an API, or changing settings needs
separate approval. Each run first works out which open-weight models are strongest
at that moment, so the model names in the skill are only examples. The lead sites
are listed by name and need updating as they age.

```text
Use llm-api-deals to check for new offers since the last report.
```

### stepwise-explainer

Explains a multi-step flow, or the difference between a familiar system and a new
one, as one small click-through HTML page: actors as columns, one message per step,
the concrete data for that step, and a running view of state that is normally
hidden. The agent copies the bundled template and edits a single data block; the
page has no dependencies, build step, or network access. For short two-actor flows
it uses the same structure as a numbered list in chat.

```text
Use stepwise-explainer to show how programmatic tool calling differs from
basic tool calling.
```

This is a lightweight single-page tool, separate from the Diorama plugin's
illustrated walkthroughs and collections. Hand-written messages are labelled as a
simulation. See the [skill](./handmade/stepwise-explainer/SKILL.md) and its
[template](./handmade/stepwise-explainer/assets/template.html).

### documentation-lifecycle

Establishes, audits, compacts, or checks an opinionated project documentation
lifecycle. It provides a canonical roadmap structure, durable completion
records, Hot/Warm/Cold document classes, and a task-aware documentation router
so agents load only necessary context.

Invoke explicitly when desired:

```text
$documentation-lifecycle
```

### lantern

Human-invoked, intent-first requirements clarification with one-question-at-a-
time interviewing, ambiguity scoring, assumption pressure, explicit non-goals,
decision boundaries, and testable acceptance criteria. It never starts through
implicit model selection.

```text
$lantern --standard <topic>
```

See the [English](./handmade/lantern/README.md) and
[Korean](./handmade/lantern/README.ko.md) guides.

### integration-review

Reconciles existing product requirements, API contracts, implementation, and
prior decisions before treating a gap as a blocker. Unlike Lantern's
requirements discovery, it reviews an existing system one decision at a time.

```text
$integration-review Review this screen's PRD/API gaps one by one. Show the exact
endpoint URLs and PRD sections, and distinguish blockers from unfinished code.
```

Each conversational brief explains the concrete mismatch, the affected action,
what already works, a recommendation, and one question for the right owner.
Evidence includes HTTP methods and full backend URLs, relevant fields, linked
PRD files with verified page/section locators, and original/review dates.
Obsolete blockers are withdrawn with evidence, not reported as implemented fixes.

When decision-record maintenance is authorized, all unresolved questions move
to the latest dated record; earlier files preserve resolved decisions and
forwarding links. The current question stays concise, with evidence and history
separated beneath it. Sending a note to PM or backend is pending, not approval.
Reviewing a decision never authorizes production-code changes.

This handmade skill is selected by Home Manager and uses the normal rebuild
and agent-reload process above. It requires no Lantern invocation, MCP server,
plugin, or companion application.

### chatgpt-review

Explicit-only second-opinion review through an authenticated ChatGPT web session,
using the Codex in-app browser when available. Codex's coding environment and a
ChatGPT chat tab are distinct review contexts even when model labels match;
a local subagent or API model call is not a substitute.

The workflow defaults to the web `Pro` option, reflecting the user's experience
with its ability to interpret human intent, identify problems, and suggest
solutions—not a guarantee that its conclusions are correct. The invoking agent
sends a focused, sanitized evidence packet and verifies material findings against
the current repository, diff, commands, and tests. Invocation remains explicit;
installing or testing discovery never sends a review request.

```text
$chatgpt-review review this implementation before I commit
```

### omp-update

Audits and applies OMP core updates through equally important feature/workflow
briefing and safe brownfield migration. It explains every command, hotkey, keyword,
and composer-trigger change in the reviewed range plus other substantial features,
even without enabled config, using verified usage examples and clear limitations.
It separately compares active configuration, asks only material decisions, updates
the declarative source of truth, and verifies runtime within the authorized scope;
notification-only means no approval or edit, not an omitted explanation.

```text
$omp-update
```

### create-readme

Creates a concise, well-structured project README after reviewing the complete
workspace. This curated copy comes from GitHub's
[`awesome-copilot`](https://github.com/github/awesome-copilot) repository.

Its local source directory is `external/github-awesome-copilot/create-readme/`.
Use the [staged import workflow](#updating-external-skills) below with only
`--skill create-readme`; do not run an in-place marketplace update.

### termaid

Renders Mermaid source into Unicode diagrams for direct inclusion in an agent's
response, with optional Rich terminal colors. Uses pinned `uvx` execution rather
than a permanent Termaid installation. Requires uv/uvx and a compatible Python
runtime; the first run may download the runtime and packages into uv's cache.

The skill is harness-neutral and available for both model-selected use and
explicit requests such as:

```text
Use the termaid skill to show this request flow.
```

Harnesses with named skill invocation may also support `$termaid`. There is no
OMP-specific API, hook, or tool dependency. The complete directory includes
[runnable examples for all 18 supported diagram types](./handmade/termaid/references/examples.md),
plus verified renderer limitations and guidance for visible response delivery.
Home Manager links it into `~/.agents/skills/termaid`; other harnesses can install
the same directory using their own supported skill mechanism.

### mermaid

Chooses an appropriate visual form, authors diagrams, and verifies their rendered output.
Includes all 31 official Mermaid diagram types (catalog checked 2026-10-02), each with an
adaptable example, recommended use, alternative choice, and common semantic/rendering trap.
Use it for browser/GitHub-style Mermaid graphics; `termaid` serves terminal text output.

```text
$mermaid explain this service request with the most appropriate diagram types
```

Named invocation is harness-specific; “Use the mermaid skill” is also suitable.
Read [the selection catalog](./handmade/mermaid/references/catalog.md),
[renderer guidance](./handmade/mermaid/references/rendering.md),
[syntax essentials](./handmade/mermaid/references/syntax.md), and
[styling and configuration](./handmade/mermaid/references/styling.md). The included Python
helper validates and optionally renders the 31 type examples plus the cross-type snippets
using an existing Mermaid CLI; it does not install tools.

This is an independently authored, harness-neutral skill. The former standalone
`mermaid-diagrams` installation was consolidated into it on 2026-11-02: useful nonduplicate
syntax, theme, layout, styling, accessibility, and export guidance was rechecked against the
official Mermaid 12 documentation and rewritten here, rather than vendored. The duplicate
skill is no longer part of the installation set; its generated global lock entry and runtime
directory were removed with the Skills CLI, not by editing generated state.

Home Manager declares the link at `~/.agents/skills/mermaid`; apply a normal dotfiles
rebuild to activate a new link. An agent can also read
`home/.agents/skills/handmade/mermaid/SKILL.md` directly before activation.
Other harnesses can install/copy the entire directory through their own skill mechanism.

### diagram-design

Vendored from [`cathrynlavery/diagram-design`](https://github.com/cathrynlavery/diagram-design)
at [`28471cd234817497e551aac4bbbdd4120ea800ef`](https://github.com/cathrynlavery/diagram-design/tree/28471cd234817497e551aac4bbbdd4120ea800ef).
Creates self-contained HTML/SVG diagrams with editorial styling, including
architecture, flowcharts, sequence diagrams, and data visualizations.

The complete source is `external/cathrynlavery/diagram-design/`, including its
references, HTML assets, Python helpers, and an additional copy of the upstream
MIT `LICENSE`. No local adaptations are applied. It is registered for deliberate
standalone or project installation, not selected for Home Manager installation.
The skill's onboarding, import/export, and optional network guidance apply when
invoked; registering this source does not execute those workflows.

### Jakub Krehel's interface skills

Vendored from [`jakubkrehel/skills`](https://github.com/jakubkrehel/skills) at
[`f8457b0f6c786ae1342d20ecd85ef8e332d652a2`](https://github.com/jakubkrehel/skills/tree/f8457b0f6c786ae1342d20ecd85ef8e332d652a2).
The collection includes:

- `better-interface`: combined interface review using the focused `better-*` skills, motion included.
- `better-accessibility`: keyboard, focus, semantics, forms, and screen readers.
- `better-colors`: palettes, semantic tokens, color formats, and contrast.
- `better-layout`: grouping, alignment, spacing, shrinking, wrapping, and responsive structure.
- `better-motion`: what should animate, with exact durations, easing, and recipes for enters, exits, icon swaps, shared layout, and drag.
- `better-typography`: font choices, sizing, wrapping, and OpenType features.
- `better-ui`: surfaces and icons: radius, optical alignment, shadows, and icon states.
- `better-writing`: interface labels, errors, confirmations, and other product copy.
- `break`: stress-test a component with reachable scenarios on a temporary page.
- `build-design`: implement a Figma design or reference image.
- `explain-interface`: explain how a website or visual effect was built.
- `interface-review`: review interface changes in a branch, PR, or working tree.
- `state-machine`: render component states on a temporary development page.
- `variant`: explore component alternatives with a visual picker.
- `viewport-audit`: audit an app at every width from phone to desktop, fix what breaks, and save annotated before and after screenshots (explicit invocation only).
- `afk`: work through a project unattended, build the best improvements on a local branch, and leave a report (explicit invocation only).
- `upskill`: study a project and past agent sessions, then propose and build skills, hooks, and automations (explicit invocation only).

### Emil Kowalski's design and animation skills

The [public skill page](https://emilkowal.ski/skill) points to a repository now
named [`emilkowalski/skills`](https://github.com/emilkowalski/skills).
This copy is pinned to
[`ea0f5d899893ac08b4ca2e6d7742366844f86882`](https://github.com/emilkowalski/skills/tree/ea0f5d899893ac08b4ca2e6d7742366844f86882)
and contains all 23 public skills at that revision:

- `emil-design-eng`: design-engineering and animation guidance.
- `animate`: implement web animations with deliberate timing and easing.
- `animate-expo`: React Native and Expo motion, gestures, and haptics.
- `animation-performance`: diagnose animation bottlenecks and improve frame performance.
- `animation-vocabulary`: describe motion precisely when directing an agent.
- `apple-design`: Apple interface and motion principles adapted for the web.
- `ask-emil`: choose the appropriate skill for a design or animation task.
- `ask-sonner`: Sonner toast setup, styling, and troubleshooting.
- `break-ui`: stress-test interfaces with difficult content and data.
- `choreograph`: coordinate timing and motion across multiple elements.
- `find-animation-opportunities`: identify useful motion without over-animating.
- `fix-layout-shift`: find and fix layout shifts, with before and after videos of each fix (uses `ffmpeg`).
- `gestures`: implement drag, swipe, and sheet interactions.
- `improve-animations`: audit motion and produce prioritized implementation plans.
- `interrupt-ui`: make animations interruptible, finding and fixing ones that jump, restart, ignore clicks, or block the page.
- `learn-taste`: propose reusable rules from the user's design corrections and write only approved rules.
- `mobile-native`: improve the native feel of mobile web interfaces.
- `pick-ui-library`: choose appropriate UI libraries instead of unnecessary custom implementations.
- `prototype`: compare distinct UI implementations through a visual picker.
- `remove-animations`: identify and remove unnecessary motion.
- `review-animations`: review existing motion against explicit standards.
- `ui-research`: research how leading products and components solve a UI problem, then recommend one approach with exact values.
- `write-swift`: modern Swift types, concurrency, performance, and testing.

### Activating the upstream collections

Both collections are committed registry sources, not downloads performed at agent
startup, and neither collection is globally linked by default. To select skills
for Home Manager installation, add their names and grouped source paths to
`selectedAgentSkills` in `home.nix`, then apply `./rebuild.sh` from the repository
root and restart a skill-aware agent to refresh discovery. A rebuild alone does
not install unselected collection skills.
On a new machine, first follow the repository's normal Nix/Home Manager bootstrap;
selected skill files require no separate `npx skills add` step.

Use `external/jakubkrehel/<name>` or `external/emilkowalski/<name>` in the
standalone installer's source path; the installed skill name remains unchanged.
Install related skills together when an upstream skill refers to its siblings;
in particular, `better-interface` delegates to the focused `better-*` skills.
Keep bundled reference files and each skill's MIT `LICENSE` with the skill.
The skill text does not install its suggested UI libraries, browser tools, or
language toolchains; those remain prerequisites of the project being worked on.

Upstream explicit-invocation metadata is preserved. Some skills intentionally
create temporary preview routes, write implementation plans, or suggest project
dependency installation when invoked; importing them does none of those things.
Harnesses differ in how they enforce invocation metadata. In particular,
`animate` suggests calling `pick-ui-library`, but the latter is explicit-only:
do not treat a cross-skill suggestion as permission to bypass that restriction.

### CloudAI-X Three.js skills

These are opt-in references for Three.js r186, not a Three.js installation.
Start with `threejs-fundamentals` for a new scene or `threejs-react-three-fiber`
for React. Select the relevant [skill directory](external/cloudai-x/) for a project:

- Scene content: `threejs-geometry`, `threejs-materials`, `threejs-lighting`, `threejs-textures`.
- Motion and input: `threejs-animation`, `threejs-interaction`.
- Rendering: `threejs-shaders`, `threejs-postprocessing`, `threejs-performance`.
- Assets: `threejs-loaders`, `threejs-asset-pipeline`.

### arjun988 Blender skills

These are opt-in skills for building assets in Blender: modeling, materials,
lighting, animation, art styles, game genres, and engine export. They are pinned to
[`7b6c2b1`](https://github.com/arjun988/blender-skills/tree/7b6c2b12b00c9774d4e504f785db32ce9761f250).
Start with `blender-director`, which picks the other skills for a task. The complete
list is the [source directory](external/arjun988/) and the
[upstream guide](https://github.com/arjun988/blender-skills/blob/7b6c2b12b00c9774d4e504f785db32ce9761f250/SKILLS_GUIDE.md).

Install the whole folder into a Blender project rather than globally. Many skills
read shared files through `../references/`, so keep `references/` beside them:

```bash
mkdir -p .agents/skills
cp -R ~/.dotfiles/home/.agents/skills/external/arjun988/. .agents/skills/
```

Use `.claude/skills` instead for Claude Code. The skills drive Blender through the
separate [Blender MCP](https://github.com/ahujasid/blender-mcp) server, which this
repository does not set up. `meshy-3d` sends prompts, images, or models to the paid
Meshy service and needs `MESHY_API_KEY`.

Local differences from upstream:

- `blender-director/SKILL.md` drops one of two duplicate `role` keys. The Skills CLI
  skips the upstream file because of it
  ([issue 5](https://github.com/arjun988/blender-skills/issues/5)), so this skill has
  no lockfile entry.
- `references/` is upstream's shared folder, not a skill. The Skills CLI does not
  import it.

### Updating external skills

Skills CLI 1.7.0 writes to `<cwd>/.agents/skills/<name>` and keeps one
`skills-lock.json` at `<cwd>`. Its lock's `skillPath` is an **upstream** path, not
the local grouped destination. Keep the existing full lock and use staging so
an import cannot flatten this checkout or overwrite handmade skills.

From the repository root, prepare a fresh staging directory:

```bash
repo="$PWD"
stage="$(mktemp -d)"
cp "$repo/home/skills-lock.json" "$stage/skills-lock.json"
```

Run **one** of these imports in that same shell. For an update, replace a pinned
SHA with the reviewed upstream commit; the commands shown for Jakub and Emil
reimport the currently recorded revisions, not the latest versions.

#### Jakub Krehel

```bash
(cd "$stage" && npx --yes skills@1.7.0 add \
  https://github.com/jakubkrehel/skills/tree/f8457b0f6c786ae1342d20ecd85ef8e332d652a2 \
  --skill '*' --agent codex --yes)
```

Destination: `home/.agents/skills/external/jakubkrehel/<name>/`.

#### Emil Kowalski

```bash
(cd "$stage" && npx --yes skills@1.7.0 add \
  https://github.com/emilkowalski/skills/tree/ea0f5d899893ac08b4ca2e6d7742366844f86882 \
  --skill '*' --agent codex --yes)
```

Destination: `home/.agents/skills/external/emilkowalski/<name>/`.

#### CloudAI-X

```bash
(cd "$stage" && npx --yes skills@1.7.0 add \
  https://github.com/CloudAI-X/threejs-skills/tree/0e181866f095b5f06d005133876e926515390d95 \
  --skill '*' --agent codex --yes)
```

Destination: `home/.agents/skills/external/cloudai-x/<name>/`.

#### arjun988

```bash
(cd "$stage" && npx --yes skills@1.7.0 add \
  https://github.com/arjun988/blender-skills/tree/7b6c2b12b00c9774d4e504f785db32ce9761f250 \
  --skill '*' --agent codex --yes)
```

Destination: `home/.agents/skills/external/arjun988/<name>/`.
The command imports 94 skills. Copy `.claude/skills/references/` and
`.claude/skills/blender-director/` from the same revision by hand. Remove the
`role: specialist` line from the director unless upstream has fixed it, in which case
let the installer import it.

#### Cathryn Lavery

```bash
(cd "$stage" && npx --yes skills@1.7.0 add \
  https://github.com/cathrynlavery/diagram-design/tree/28471cd234817497e551aac4bbbdd4120ea800ef \
  --skill diagram-design --agent codex --yes)
```

Destination: `home/.agents/skills/external/cathrynlavery/diagram-design/`.
Restore the upstream repository-root MIT `LICENSE` from the same revision into
this staged skill directory before applying it. The command reimports the
recorded revision; replace the SHA only after reviewing the intended update.

#### GitHub awesome-copilot

```bash
(cd "$stage" && npx --yes skills@1.7.0 add \
  https://github.com/github/awesome-copilot \
  --skill create-readme --agent codex --yes)
```

Destination: `home/.agents/skills/external/github-awesome-copilot/create-readme/`.
This command follows the upstream default branch. Use a reviewed `/tree/<commit>`
source URL instead when a pinned revision is desired.

#### Review and apply the staged import

1. Inspect `$stage/.agents/skills/` and the generated `$stage/skills-lock.json`.
   Confirm only the intended source's entries changed and unrelated lock entries
   remain intact. Do not merge generated lock fragments or hand-edit their hashes.
2. For Jakub, Emil, CloudAI-X, and arjun988, restore the repository-root MIT `LICENSE` from the
   selected upstream revision into **every** staged skill directory. These redistribution
   copies are additional to the upstream skill contents covered by the lock hash.
3. Replace only the reviewed skill directories in the appropriate destination
   above with their staged counterparts. Replace whole skill directories rather
   than merging files, so obsolete companion resources do not survive. Never copy
   the staging `.agents/skills` root wholesale into the repository or the live home.
4. Copy the complete generated `$stage/skills-lock.json` back to
   `home/skills-lock.json`. An upstream skill disappearing does not authorize
   automatic removal: resolve its callers and remove its lock entry through the
   installer's supported removal command in staging before copying the lock back.
5. Reconcile added or removed skills with this registry and the collection lists
   and revisions above. Review `selectedAgentSkills` in `home.nix` separately:
   update it only for an intentional default-set change or a selected source-path
   change, not automatically for new registry entries. Review the diff and local
   resource links.
   Verify the staged flat inventory with:

   ```bash
   (cd "$stage" && npx --yes skills@1.7.0 list --agent codex --json)
   ```

6. Evaluate both Home Manager host configurations. Rebuild when selected link
   targets or allowlist membership change, then restart skill-aware agents.
   Finally remove the disposable staging directory. Do not run blanket/global
   skill updates.

The staging inventory describes the selected import, not all grouped repository
sources or the global installation set. This registry covers the sources;
`selectedAgentSkills` in `home.nix` defines the Home Manager-managed skill links.

## Other agent harnesses

If a harness does not support the Codex installer, copy the selected skill
directory into that harness's documented user or project skill directory. Keep
the complete directory so `SKILL.md`, `agents/`, `references/`, and other skill
resources remain together.

This repository stores only portable, reviewed skill sources. Credentials,
authentication state, sessions, generated caches, and machine-local runtime
state must remain outside the repository.
