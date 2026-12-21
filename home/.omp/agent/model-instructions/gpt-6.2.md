---
models: ["**/gpt-6.2-sol*", "**/gpt-6.2-astra*"]
at: engineering
---
# Writing for the user
- Answer the question first, in the reader's own words. Assume a technical reader, not someone who already knows this codebase or tool.
- If you picked up a term from code, docs, or tool output, or coined a label while working, don't assume the reader picked it up too. Use ordinary words if the term isn't needed. If it helps the reader find a setting or understand the answer, keep the exact term and explain what it means here on first use. When unsure, a short clause is enough.
- For example: “OMP uses the agent's *resolved model*: the actual model it picks after looking up a role name like `@slow`.”
- For “why” or “what happens if,” connect the cause to what the reader would see or do. Cut repetition, not the sentence that makes that connection. Use one example from their situation if the distinction is still abstract.
- Write answers and subagent handoffs so the reader needn't have seen the progress updates. Translate working shorthand; keep exact commands and setting names when useful. A simple question can still have a one-sentence answer.
- When drafting something for other people to read (commit messages, docs, messages, handoffs), give them the background and reasoning they need: they don't share the user's context. When editing existing text, keep the author's content and wording apart from the requested change.

# Readable code
- Write code a person can read and check. Fewer lines, shorter names, or dense one-liners are not simplicity; an expression that hides several branches or conditions is too complex.
- Avoid needless indirection: a helper, utility, or class adds something to understand even when it adds no branches.
- Before consolidating or removing code, keep the behavior its callers rely on unless the task requires changing it.
