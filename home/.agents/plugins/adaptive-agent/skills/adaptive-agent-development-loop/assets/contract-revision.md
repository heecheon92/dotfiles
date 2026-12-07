# <What this repository sends>: contract for <the receiver>

<!-- One file per direction, maintained by the side that sends. The receiver builds from this
file alone, so it must be complete and current. Generate the schema and take examples from
real output; do not write them by hand. Keep it where both sides can read it. -->

**Revision <n>** · YYYY-MM-DD · sender at commit <sha or "not committed yet">

## Changes since revision <n-1>

<!-- Newest first. For each change: -->

1. **<What changed>.** <One or two sentences on what the receiver will now get and why.>
   - *Example:* see "<example name>" below.
   - *A receiver built for revision <n-1>:* accepts it unchanged / **refuses it** (<why>).
   - *Order:* none needed / **receiver deploys first** / receivers cannot be redeployed, so
     the change is one an old receiver tolerates.

### What the receiver has to build

- …
- Nothing to build for: <changes that are server text only>.

### Not changed

- <shapes the receiver might wonder about>

## The shape

<!-- Generated. Say which command regenerates it. -->

```json
{ }
```

## Rules the schema cannot express

<!-- Presence and ordering rules, limits, what never appears together. -->

- <field> is present exactly when …
- At most <n> … per reply; the whole reply stays under <size>.

## Examples

<!-- Each taken from the real entry point on synthetic data. Name them so changes can
point at them. Include the awkward ones: the limit reached, the refused-then-corrected. -->

### <example name>

```json
{ }
```

## Earlier revisions

| Revision | Date | Summary |
|---|---|---|
| <n-1> | | |
