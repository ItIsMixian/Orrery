# Implementation

Plans live under `docs/implementation/plans/` and describe how an approved design will be implemented.

Every active plan should map:

1. Applicable effective ADRs
2. Approved Design sections
3. Concrete implementation targets
4. Validation commands or review criteria
5. State Docs that must change

A completed checklist is not evidence by itself; implementation, validation, and State Docs take over after delivery.

## Work-package authoring block

Write the purpose once in the Implementation Plan. Task registration and graph cards should reference this block,
not maintain another independently edited summary. Apply the same convention in single-session and multi-agent work.

For each concrete work package, retain a stable ID and section anchor:

```markdown
<a id="package-example"></a>
### Package EXAMPLE: Human-readable work name

Package ID: EXAMPLE
Purpose: One or two sentences explaining the problem solved and intended result, not current progress.
Primary module: Existing project module ID, or explicitly unassigned
Related decisions: Links to the applicable ADR sections

Scope: Included changes and exclusions
Deliverables: Concrete outputs and their expected references
Acceptance: Observable completion criteria and required review
Dependencies: Specific inputs and the stage at which each is needed
```

Replace the example and write project-specific content; do not create a task from template placeholders.
The plan path, package ID, anchor and actual committed authority revision form the registration reference.
Capture the revision after commit; do not put the document's own future commit SHA inside itself.
Record delivery/progress separately from Purpose. A material goal change updates the Plan and its referenced version.

Older plans remain readable. Add a missing purpose when that work is next maintained; do not bulk rewrite history.
A graph source reader should open the task's referenced Plan version/section first, related ADRs second, with
latest-version viewing explicitly distinguished. These authoring conventions do not by themselves implement
registration, automatic status updates or a source-document viewer.
