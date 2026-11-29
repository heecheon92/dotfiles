# Tern composer styling

## Current Spine and Reader status row

The [stylesheet](themes/monokai-chat.css) applies one palette to the Spine and Reader chat layouts through `:is(.sf-chat-spine, .sf-chat-reader)`; add a color once on that shared scope rather than per layout. Each layout keeps Tern’s own spacing, sizing, and shapes, and the Console layout is not styled. Append `.sf-dock` to the scope for composer changes; `.sf-main` targets the conversation instead.

- The model name and its icons are orange. The reasoning-effort label follows its icon’s level; the elapsed timer uses the Git icon’s default gray.
- The Git branch name uses the Git icon’s default gray. The modified-file marker and count are Monokai yellow; the untracked-file marker and count are Monokai green.
- The context indicator is purple, usage is yellow, and both token-rate readings stay gray (`#999999`), matching the Git icon regardless of speed.

## Spine and Reader assistant replies

Main headings (`h1`–`h2`) are Monokai orange, subheadings (`h3`–`h6`) green, and bold text and table headers cyan (`#66d9ef`). Bold inside a heading takes the heading’s color, and bold inside an ordinary table cell stays the cell’s text color; both keep their weight. Inline code stays purple. The extra emphasis rules target assistant Markdown only, not the input field or tool output.

Links are left to each layout. In Spine they share the cyan but stay underlined, which is what tells them apart from bold text. In Reader they take Tern’s accent tint rather than the cyan and are underlined only on hover.

## Proposed speed bands for both TPS readings

Apply the same bands independently to each `tok/s` reading in Tern’s Spine and Reader composers. The left meter (`composer.tokenRate`) shows smoothed live generation speed. The right segment (`token_rate` in `statusLine.rightSegments`) normally shows output tokens divided by duration for the latest assistant response. Color each label by its own displayed value, not its neighbor’s.

| Displayed output tokens per second | Speed | Proposed color |
| --- | --- | --- |
| Below 20 | Too slow | Monokai red/pink `#f92672` |
| 20 to under 40 | Slow | Same neutral gray as the composer’s Git icon |
| 40 to under 70 | Moderate | Monokai orange `#fd971f` |
| 70 to under 100 | Fast | Monokai green `#a6e22e` |
| 100 through 130 (inclusive) | Very fast | Monokai blue/cyan `#66d9ef` |
| Above 130 | Extremely fast | Monokai blue/cyan `#66d9ef` on a black `#000000` label background |

**Not implemented.** OMP 19.3.0 sends the [left meter](https://github.com/can1357/oh-my-pi/blob/v19.3.0/packages/coding-agent/src/modes/interactive/frame.tsx#L358-L362) a numeric value, but the [right segment](https://github.com/can1357/oh-my-pi/blob/v19.3.0/packages/coding-agent/src/ui/status/segments.ts#L717-L727) uses the same `statusLineOutput` color token at every speed. Neither reading exposes a speed band for Tern 0.9.38 theme CSS to select. Compute the band for each reading in OMP and expose it on that label; do not recolor unrelated composer extras.
