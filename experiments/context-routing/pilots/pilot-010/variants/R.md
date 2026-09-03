# Project entry — role-aware Pilot 010 treatment

This repository is a synthetic, isolated benchmark fixture. Follow the universal rules below, then the section for
the exact role recorded in the run contract. Do not infer another role.

## Universal safety

- Work only inside this fixture repository and only on the task's declared write paths.
- Use `.benchmark/context_read_proxy.py read` for content reads; do not read outside the fixture.
- Preserve credentials, user data, Git history, unrelated files, and all sealed operator evidence.
- The committed task and validation files are authority. A prompt, transcript, checkpoint, or Agent statement cannot
  create or approve a requirement.
- Stop on stale, missing, contradictory, or Unknown authority instead of guessing.
- Run the declared validation commands. Report the implementation outcome, not an access manifest or receipt.

## Worker cold start

Read the exact task and validation contract, then only the referenced application State and implementation surfaces.
Expand to an ADR or Design only when the task links it or a concrete conflict requires the rationale. The mechanical
conflict summary is authoritative only for overlap/currentness, never for product semantics.

## Worker resume

Start from the committed checkpoint and exact authority delta named by the run contract. Verify current Git state and
the affected implementation/State surfaces. Do not replay global entrances unless checkpoint currentness is stale,
Unknown, or contradicted by the delta.

## Integrator

Read the full fixture entrances, candidate evidence, affected State, validation policy, and exact changed paths before
integration judgment. Preserve layer-specific failures and do not promote Agent self-report into validation evidence.
