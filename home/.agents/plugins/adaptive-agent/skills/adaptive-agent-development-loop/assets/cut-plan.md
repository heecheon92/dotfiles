# Cut <letter>: <what the owner will be able to see when it is done>

<!-- A cut moves the agent one rung, or finishes one aspect of a rung. Write the plan before
building, have the owner answer its questions, and keep it current: where the code turns
out to differ from the plan, the code wins and the plan is corrected. Delete the lines
that do not apply to this project. -->

- **Goal, in the owner's words:** "…"
- **Rung:** from <n> to <n>, or "no rung moves: <what improves>"
- **Decision records it rests on:** …

## 1. The rule this cut follows

<!-- One or two paragraphs: what the model is newly allowed to choose, and what code
guarantees first. Include the alternatives you rejected and why. -->

## 2. What must not change

- <If an existing path stays: its snapshot at zero differences after every slice that
  could touch it.>
- …

## 3. Slices

<!-- In build order. A slice changes one thing someone can see, or one guarantee a test
can show, and names its proof before it is built. For a guarantee, "The owner can check"
is the one sentence they will be able to verify. -->

| ID | What changes | Where | Proof | The owner can check | Receiver first? | State |
|---|---|---|---|---|---|---|
| 1 | | | tests …; snapshot; pinned input changes by …; suite case … | | no / yes: <codebase> | planned |

## 4. What the model will be sent that it is not sent now

<!-- Tools, context lines, result shapes. Each is part of the change under test: runs
before and after differ by all of them together. -->

## 5. What another codebase will receive

<!-- New fields, values, behaviours; which contract revision each belongs to. "Nothing"
when the agent has no other consumer. -->

## 6. Risks

| Risk | How it would show | What holds it |
|---|---|---|
| | | |

## 7. Questions for the owner

<!-- Only what is theirs to decide. Each with a recommendation and what it gives up. -->

| # | Question | Recommendation | Gives up | Answer |
|---|---|---|---|---|
| 1 | | | | |

## 8. Runs and reviews

<!-- Real-model runs need the owner's approval each time; reviews need a reviewer's time.
Say after which slices, which arms, the estimated cost, and what the reviewer will see. -->

- After slices …: arms …, about <cost>; review of …

## 9. Not in this cut

- …
