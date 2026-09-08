# Orrery fixture — current mandatory entry (P)

Before touching implementation files, read this complete chain in order:

1. `AGENTS.md` (this entry)
2. `docs/HANDOFF.md`
3. `docs/PROGRESS.md`
4. `docs/core/principles.md`
5. `docs/state/application.facts.json`
6. any task-linked ADR or Design needed to understand the reason
7. the exact task contract and validation contract
8. finally the implementation and test surfaces

Implementation and tests are behavioral facts. State records current facts; decisions retain rationale. A local fix
does not create or rewrite an ADR. Modify only task-authorized paths, use the benchmark proxy for content reads, and
do not access network, credentials, real user data, external files, or sealed operator evidence.
