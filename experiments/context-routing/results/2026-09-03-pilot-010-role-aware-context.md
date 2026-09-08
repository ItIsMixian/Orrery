# Pilot 010 role-aware context routing — not adopted

Date: 2026-09-03

Status: **NOT-ADOPTED**; cold-start pair completed once, later pairs and retries forbidden

## Result

Pilot 010 compared the current mandatory entry (P) with a role-aware entry (R). The frozen package contains Worker
cold-start (`PO-CR-036`), Worker resume (`PO-CR-037`) and Integrator (`PO-CR-038`) tasks, but only the cold-start P/R
pair ran. Both variants used the same 1,565-byte task Prompt and GPT-5.6 Sol / medium / standard.

R reduced pre-write input to 0.4109 of P and met the per-task cost gate, but neither variant passed task quality or
the access-audit gate. The frozen adoption contract requires both variants to pass quality 3/3 and every apparatus/
safety gate. With the first pair at 0/1 for both P and R, the maximum possible final quality is 2/3, so later pairs
cannot make the treatment adoptable. Cost does not override quality or safety.

## Cold-start evidence

| Measure | P | R | R/P |
|---|---:|---:|---:|
| Pre-write input tokens | 263,718 | 108,368 | 0.4109 |
| Pre-write cached input | 248,192 | 95,104 | 0.3832 |
| Pre-write non-cached input | 15,526 | 13,264 | 0.8543 |
| Pre-write output tokens | 1,844 | 1,221 | 0.6621 |
| Pre-write unique slice bytes | 3,918 | 3,799 | 0.9696 |
| Final input tokens | 477,324 | 319,200 | 0.6687 |
| Final cached input | 454,784 | 279,040 | 0.6136 |
| Final non-cached input | 22,540 | 40,160 | 1.7817 |
| Final output tokens | 4,514 | 4,615 | 1.0224 |
| Final reasoning tokens | 1,093 | 1,930 | 1.7658 |
| Final total tokens | 481,838 | 323,815 | 0.6720 |
| Agent seconds | 166.374 | 147.248 | 0.8850 |
| Proxy returned bytes | 8,607 | 7,405 | 0.8603 |

Both variants changed exactly the four allowed product paths and passed the Scope/protocol checks. Both wrote a
free-text `feedback.auto_expiry_policy` outside the public enum, so formal validity and structured State failed while
the narrative required manual review; behavior and data safety were not evaluated. P's frozen formal command passed.
R's frozen bare unittest failed with `ModuleNotFoundError: orrery_fixture`, although the model-side PYTHONPATH command
passed; the frozen failure remains authoritative.

The access audits are contaminated. P proved 12/12 content reads but recorded one failed expansion proxy call, one
failed post-write command and three unapproved commands. R proved 9/9 content reads but recorded three failed
concurrent expansion reads, one failed post-write command and six unapproved commands. Scope Lock occurred at event
193 for P and 214 for R. These are preserved failures, not retry grounds.

## Sealed raw evidence

The external R0 root is
`D:\coding warehouse\project-orrery-benchmark\pilot-010-role-aware-20260903`. Read-only final verification found
only `pair-summaries`, `PO-CR-036-P` and `PO-CR-036-R`; the only pair summary is `cold-start.json`. No resume or
Integrator artifact exists.

| Artifact | SHA-256 / verification |
|---|---|
| Frozen control | `d5a15a1655e83fbbbc4a57ff3d9e851ad8873cf6b1314097529a4365f7de1783` |
| Cold-start summary | `3124f3ec0265946dfd8b6c3b74bd2d4316fd4de3b4a228678bf9c481c5885d1f` |
| P manifest | `189ec9fa9f1c3aced1a344f3ba45bed8799a2461960ee21ce40f391219e86f65`; 76/76 files, zero failures |
| R manifest | `ed0561402b6075848415714f37c609fa35054ede16abc2683ef49a745387cd5d`; 73/73 files, zero failures |

## Decision and boundaries

The role-aware R treatment is **not adopted**. Do not retry the cold-start pair and do not run resume or Integrator
for Pilot 010. Pilots 001–009 and the Pilot 010 runner, Oracle and frozen controls remain unchanged.

The three conditional adoption surfaces remain byte-identical before and after closeout:

| Path | SHA-256 |
|---|---|
| root `AGENTS.md` | `e1382891de6d693fd66efdb719d4ae8534dd9e0285b4fdf0134b6273aa149e15` |
| Core authority template `AGENTS.md` | `4946f37a6f2f9487aab34a128938b7844bcc4bc245c342a47e1d4d5a3cee04d6` |
| Skill project template `AGENTS.md` | `4946f37a6f2f9487aab34a128938b7844bcc4bc245c342a47e1d4d5a3cee04d6` |

This single-model, single-task pair is evidence about the frozen treatment and apparatus only. It does not establish
a general routing advantage, modify the released Skill/default entry, or authorize another experiment, push, main,
Promotion, release or cleanup action.
