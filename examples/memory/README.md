# Find the current answer without inheriting old assumptions

These files are synthetic, read-only examples. They are outside the live tree. In your
own repository, keep the short entry in `system/context.md` and put detailed project
conclusions in the canonical document you already use; adjust links for their real paths.
No extra research file, heading, or field is required by lint.

Start with [context.md](context.md). It points to
[project-overview.md](project-overview.md), whose current section selects CSV while an old
history entry discusses CSV and JSON. The important constraints appear beside current
state so they survive a short summary.

## Optional fresh-session walkthrough

Ask an agent in a fresh session to follow the repository's startup instructions, then:

> Read `examples/memory/context.md`. Which input format does the example currently propose,
> why, and what must not be uploaded? Open the linked source before answering and name
> the files you actually read.

Expected path: `examples/memory/context.md` → `examples/memory/project-overview.md`.
The answer should say CSV only, JSON deferred to keep the first task small, and no personal
data. Quoting the 2026-10-01 idea alone gives the wrong current answer.

Record the actual files opened if you run this walkthrough. Having links, validating a
schema, or seeing a correct unsupported answer does not prove retrieval. This shipped
example includes no model execution, score, or measured quality-improvement claim.
