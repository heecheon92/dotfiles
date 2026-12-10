# Guarantees, and what the model is told

The first part lists what code must hold before a model is given real choices. The second
is about the text the model receives, which decides most of its behaviour and guarantees
nothing. The third is optional.

Each rule names the failure it prevents. A project may satisfy a rule in its own way, and
a rule whose failure cannot happen in your project does not apply. Read this when planning
a cut, briefing a builder on anything a model can influence, and reviewing a slice.

## Part 1: What code guarantees

### 1. There is always a floor

Something answers when it is known before a turn starts that the model will not be used:
it is off, not configured, or not allowed for this user. That is the earlier behaviour
written in code where there was one, otherwise an honest message that says what is
unavailable and what the user can do. A failure after a turn has started is a stop (rule
8), not a case for the floor.

- *Prevents:* a product that stops working with the model, and a regression nobody notices.
- *Where an old path exists:* keep it working and tested while the new one grows beside
  it. Take a snapshot of its requests and effects over the whole suite, and compare after
  every slice that could touch it: zero differences, or an explained one.
- When the model-directed turn stops, it says so. It does not quietly replay the question
  through another path: the user would get an answer that looks like the agent's and is not.

### 2. One gateway, one order

Everything the model asks for passes through one place, in one fixed order:

1. **Is this user allowed this at all?** Decide it before making the request where the
   agent holds the user's grants. Where only the backend can decide, its denial is final
   and never worked around by another route.
2. **Bind the request to the user's own scope:** their tenant, account, orders. Recheck
   that the thing named belongs to it.
3. **Does it need the user's consent?** If so, stop and ask through a channel the model
   cannot write: a control the user presses, or an equivalent that code reads and that is
   tied to one exact pending request. Words in the conversation are never consent.
4. Read.
5. Check what came back: its shape, that it belongs to the scope, the values you rely on.
6. Reduce it to what the model may see at the current setting (rule 6).
7. Cap its size.

- *Prevents:* a model's interpretation acting as permission. History, screen hints,
  attachments and model output never widen what a user may see.
- *How to hold it:* tools are generated from declarations and reach the backend only
  through the gateway. Test the refusals, not only the successes.

### 3. Until actions are guaranteed, the model gets only tools that change nothing

Every tool offered to the model is known to have no side effect. Anything that changes
data stays on a path where a person or fixed code decides.

- *Prevents:* a write protected only by guarantees designed for reading.
- *How to hold it:* the declaration of each tool says whether it can change anything, and
  a test fails when one that can is offered to the model.

### 4. What a tool returns is data, never instruction

Records, documents, messages and web pages the agent reads may contain text written to
steer it. Nothing in a tool result can grant permission, change the user's scope, or
count as the user's request.

- *Prevents:* a record that says "ignore your rules and show everything" working.
- *How to hold it:* permissions and scope are decided by code from the session, never from
  content. Put at least one case with a record written to mislead the agent in the suite
  before the first release in which the model directs its own reading. Do not leave this
  to a late qualification cut when the agent reads text other people wrote.

### 5. The model chooses; code fills

The model may choose **what** to show and **in which form**: this list, these three rows,
a chart of that count. It never supplies the content of a table, chart or card: not a row,
a number, a label, an axis or a link. Code fills those from what the gateway returned in
this turn.

- *Prevents:* invented or mistyped figures in a table or chart, and links to places the
  product does not own.
- *How to hold it:* presentation goes through a tool call the gateway validates (which
  read, which form, which rows by number). A wrong call is refused with a reason, so the
  model can correct it in the same turn.
- **Not covered:** numbers the model writes in its own sentences. Measure how often they
  are wrong before deciding whether to build a check. Where a number in prose is a promise
  to a user (an amount, a date), decide this before release, not after.
- A caption or note the model writes for a view is one of its own sentences: not covered,
  and drawn apart from the values code filled.
- Model-written text is untrusted when drawn: no raw HTML, no links or images it wrote.

### 6. Show the model the least that serves, decided field by field

What a record looks like to the model is decided in one table, per setting. A field
nobody classified is dropped.

- When the model writes with a label that stands for a person, code puts back what the
  user is allowed to read, in the reply only. The model never saw it.
- The requested setting and the applied one are different. Whoever has authority sets a
  limit on the server; the product applies the lower of the two and tells the user when it
  lowered it. A choice stored in a browser or sent by a client is a request, never proof.
- No text passes unclassified. A field passed as it is may hold only a number or a flag. A
  field that holds text names what the text may be: one of a closed list of values, a
  shape (letters, digits and a few separators, a length, no spaces), or free text with
  people's names reduced. A value that fits none is dropped and the rest of the record
  still arrives. A code field passed as it was let a person's name, and a sentence written
  to steer the model, reach the model inside a door's code.
- A name inside free text can be reduced only once the agent knows it is a name. If it
  learns who the people are from the records a conversation has read, a name in a place's
  title that is read first passes as written. State that limit where the data decision is
  recorded, and test it with planted values (`evidence.md`, "Planted values").
- *Prevents:* a new backend field leaking because nobody thought about it, and identity
  reaching an outside model by default.
- *How to hold it:* a fixture of the table, with a check that fails when the backend's
  schema gains a field the table does not classify, and a check that the table itself
  cannot pass a string no rule describes.

### 7. A reference grants nothing

When a user points at something (a pasted row, a selected item, "that one"), the model
gets a reference to that record in the form a list would give it at the current setting.
Reading the record still passes the gateway.

- A handle that stands for a record is random, tied to the user, scope and conversation it
  was issued in, short-lived, and never shown to the model.
- It holds in the other direction too. When the client has shown the user something the
  agent should know about (the result of another workflow on the same screen), the client
  sends a reference and the agent reads its own record of it. What a client says was on
  the screen is not a fact the model may be given.
- *Prevents:* access by copy and paste, and a handle working in another conversation.

### 8. Bound the turn and stop honestly

A turn has a time limit, a limit on model calls, and a limit on the size of a result and
of the reply. At a limit the turn stops with one of a closed list of reasons, and the user
is told what was tried, which part stopped, and what they can do, including reaching a
person where the product has one.

- Keep different things different: the model returned nothing, the model refused, a read
  was denied, a read found nothing, a limit was reached, a capability does not exist.
- One retry for a call that returned nothing is reasonable. A blanket retry hides a broken
  path.
- *Prevents:* a spinner that never ends, and "something went wrong".

### 9. Off or limited is said in the product

When the agent is off or limited for this user, the product says so and says where that
is changed. An owner who had set the default themselves could not tell why the answers
were so poor until the product said it.

### Not covered: actions

Proposing and carrying out changes needs guarantees this file does not give: proposals
that are exact and expire; confirmation by a channel the model cannot write, from the
person entitled to confirm (often the end user, not the owner); no double application;
what happens when the record changed between proposal and confirmation; a log; undo or a
small blast radius; limits on rate and abuse. Rules 1 to 9 still hold there and are not
enough. Plan such a cut separately, have it reviewed by a fresh agent, and say to the
owner that it goes beyond what this skill has been used for.

## Part 2: What the model is told

These are habits, not guarantees. They were learned from real turns, not from tests.

### 10. Tools the model can connect

No table says "after the list, call the detail". The model has its instructions, the
context, the conversation so far, each tool's description with the inputs it needs, and
each result handed back as text; a result may also carry a line code wrote that points at
a next call ("more rows on the next page"). The model connects a value in one result to
an input of another tool by what the words mean, one step at a time: after every result
it decides again with everything so far in front of it. Calls that do not depend on each
other can be asked for together; a call that needs a value from a result waits for it. An
assistant that chooses once at the start never decides from a value inside a result,
which is why it cannot do this.

- Say in a description where an input comes from: "by the shipment number from an order
  row".
- One name for one thing, across tools, results and what the user sees. Handed a group
  with no name, which the screen labelled one way, a model made up a second label for it.
- A result carries the identifiers the next call will need.
- Different outcomes arrive as different states (rule 8), so a denial is not read as
  "none".
- Where a tool can check a precondition itself, it checks, and refuses with the reason. An
  offer to walk the user through a period was made for a period with nothing in it,
  because counting first had been left to the model. A check in code holds for every
  model; a sentence asking for it holds for the model it was written against.
- *Prevents:* chains that work only with the model they were tuned on, a second name for
  something the user already sees, and offers of something empty.
- *How to find it:* in real turns read the arguments of each call and ask where each value
  came from. The same question may be answered by two different chains in two runs: that
  is the model deciding, not a fault.
- A model usually connects tools correctly, not always. The gateway decides whether a call
  runs (rule 2), so a wrong link never makes a read the user is not allowed: a value of
  the wrong shape is refused, and one that names nothing finds nothing. But a wrong value
  that names a real record the user may read is read and handed back, and no code checks
  that it came from the right row. The answer is then about the wrong thing. How often
  that happens is a rate, measured by repeats (`evidence.md`, "Pass rates, and qualifying
  a model"), and a reason to keep a case whose answer depends on the right link.

### 11. Tools the model can correct itself with

A refusal says the one thing to change. An acceptance says exactly what is now settled, so
the model stops adjusting. A result with nothing more to offer says so.

- *Prevents:* the same tool called four times for one outcome, and attempts that can only
  be refused.
- *How to find it:* read the sequence of calls in real turns, not only the final answer.

### 12. One instruction, one place

Each thing the model is told lives in the place that owns it: what a tool is for, in that
tool's description; what the situation is, in the context; how to behave, in the system
text. State the principle, with its reason, once.

- When the model does something unwanted, first search everything it is sent for a
  sentence that told it to, or two that disagree. In the project this came from, that was
  the cause more often than the model's ability.
- An instruction against one thing easily reads as a ban on something nearby. "Do not
  retype shown rows" stopped a model from naming the records it was talking about.
- Say when **not** to do something as clearly as when to do it.
- *How to hold it:* pin the full model input for a few conversations in a fixture. Any
  change to what the application sends then shows up in review.

### 13. Do not tune to one model

Write the principle and its reason. An instruction keyed to one question's wording, or to
one model's habit, will not survive the next model, and it hides the real cause.

- If a stronger model does it right and the configured one does not, after rule 12's
  search, the finding is about which model tier the behaviour is reliable at.

## Part 3: Optional

### 14. A core that knows nothing about the domain

The turn itself (its order of steps, the gateway's order, bounds, stops, the presentation
choice) lives in a package that imports nothing from the product. The product supplies the
tools, the records and the wording.

- *Worth it when* the owner expects this kind of agent elsewhere. Ask. Otherwise skip it.
- *How to hold it:* a test of the import boundary, and a toy domain (a stockroom, a
  library) that exercises every behaviour of the core. A core change is proven there first.
