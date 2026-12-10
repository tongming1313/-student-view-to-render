# Execution and Evidence Gate

Use this gate before and after any actual render. A promised workflow is not evidence that an image was generated.

| Condition / input | Required action | Completion evidence |
|---|---|---|
| No input view | Stop rendering and state that a source view is required. | Name the missing file; do not produce or invent a path. |
| Existing view and target material | Confirm the visible key components and locked relationships. | Record every protected object and position. |
| Fixed camera and recognized modeled content | Treat all modeled objects as immutable; change approved appearance variables only. | Source hash unchanged, staged modeled-object count/layer relationships unchanged, and no modeled geometry drift. |
| Temporary scale capture in an existing Rhino slot | Require user approval, an unmodified saved source, byte-identical project backup, and source/backup SHA256 equality before adding geometry. | Capture report shows hashes unchanged, temporary layer absent, camera/counts restored, and the backup reopened and verified. |
| Rendering tool available | Make a real image-generation call only within the user-approved change scope. | Tool execution record or provider/system response. |
| Tool returned a file | Save a new version and open the actual image. | The PNG is readable and its path resolves. |
| Inspection finds tree-crown drift | Record the deviation, revise the constraints if needed, and render again only within the approved attempt budget. | Before/after comparison and explicit verdict. |

## Additional rules

- “Tool available” means callable in the current session, not merely installed or configured.
- Save a new file; do not overwrite the source or an earlier accepted run.
- A returned path without a readable image is not completion.
- The tree-crown row is the concrete example for all fixed-object drift: trunks, canopies, benches, openings, road edges, water edges, and camera relationships follow the same evidence rule.
- A request to model, remodel, move, add, remove, scale, or reshape sourced geometry belongs to a separate modeling workflow and is not executed through image generation.
- A corrective render is a new attempt. Obtain authorization when the initial approval covered only one paid attempt.
- When drift is unresolved after three attempts on the same invariant, stop and report the failure.
- For the existing-slot fallback, failure to reopen or verify the backup blocks image generation; preserve the backup and report the exact failed check.

## Minimum report

```text
Input supplied:
Protected relationships:
Tool actually called:
Tool result:
Output path:
Opened successfully:
Detected drift:
Corrective action:
Before/after evidence:
Verdict:
```
