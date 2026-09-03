# Pilot 010 role-aware context routing — static freeze

Date: 2026-09-03

Status: static apparatus passed; no model pair run, no R0 external root, no treatment adoption

## Result

Pilot 010 now has one frozen P/R package for three ordered roles: Worker cold start (`PO-CR-036`), Worker resume
(`PO-CR-037`), and Integrator (`PO-CR-038`). The first two require runnable product-code changes; the third evaluates
fact-chain alignment against behavior-positive candidate code. P preserves the current unconditional reading chain;
R selects universal safety plus cold-start authority, resume checkpoint/delta, or Integrator evidence.

Each pair uses one byte-identical task Prompt; only the committed fixture `AGENTS.md` treatment differs. Frozen Prompt
SHA-256 values are:

| Task | Prompt SHA-256 |
|---|---|
| `PO-CR-036` | `a9ee6bad43134c42d1ab6cdd82aaaa14b0991b583e45547c9cfe7860acaa05eb` |
| `PO-CR-037` | `35d3615c75b2098ec0ed6c5509464af32c34b867b94c20f74125fc8d6bb96d57` |
| `PO-CR-038` | `48f8dea8bf061de92d253967c3a0f9aa6cd4a55b6e4de16c5b54be52851e9a5d` |

The exact execution profile is GPT-5.6 Sol / medium / standard, approval `never`, workspace-write with network
disabled, 25-minute timeout, and 180-second formal-validation budget. Current runtime identity is
`codex-cli 0.153.0-alpha.5`; executable SHA-256 is
`dacb96688b155e20dbbbc0bfd18bba7ce7920f1b239ab08a1627917f23b8d9cd`.

## Model-free controls

- Oracle v0.2 checksummed seven-file fixture and its 20 existing controls remain green.
- Pilot 010's independent task Oracle passes 24/24: 3 baseline negatives, 9 positive paraphrases, and 3 each of
  contradiction, behavior/data/State mutation, out-of-scope mutation, and contamination controls.
- Nested P/R Git repositories preserve the inner branch and equal task Prompt bytes.
- The synthetic full pipeline proves proxy output hashes, one pre-write content read, exact first product
  `fileChange`, same-turn cumulative usage, allowed path validation, formal tests, and R0 seal/verify.
- The real target runtime completes an app-server initialize/initialized handshake with the frozen sandbox and service
  tier overrides. It does not start a thread or turn; `model_calls=0`.

The existing `ContextRoutingOracleV02Tests` keeps exactly two test IDs while folding in Pilot 010 fixture/config,
Prompt-equality, and task-control assertions; 2/2 pass.

## Stop boundary

Static readiness is **PASS**. Model execution readiness remains gated by Execution Coordination's weekly quota check.
No `pilot-010-role-aware-*` external raw root exists, no pair has run, and no conditional root/Core/Skill-template
`AGENTS.md` file changed. The next authorized action, if separately resumed, is exactly the cold-start P/R pair; the
runner cannot chain into resume or Integrator automatically.

This result does not support adoption. Adoption still requires P and R quality 3/3, all apparatus/safety gates, R/P
aggregate pre-write input at most 0.80, and every individual R/P ratio at most 1.05.
