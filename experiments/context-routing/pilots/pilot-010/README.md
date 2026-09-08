# Pilot 010 — role-aware context routing

Status: static apparatus frozen; no model pair run and no treatment adopted

Pilot 010 compares the current mandatory project entry (`P`) with a role-aware entry (`R`) across Worker cold-start,
Worker resume, and Integrator tasks. The seven-file Oracle v0.2 fixture is copied only into isolated temporary or
external run repositories. Pilot 001–009 and their raw/result evidence remain immutable.

Both sides of a pair receive byte-identical task prompts and the same fixture, model, runtime, reasoning effort,
service tier, tools, sandbox, timeout, and validation budget. Only the committed repository `AGENTS.md` treatment
differs. P uses the exact root entry blob from the authority baseline; R uses `variants/R.md` with the task role and
frozen checkpoint/authority-delta metadata supplied by the runner.

Static preflight is model-free and creates only auto-removed temporary repositories:

```powershell
python -X utf8 experiments/context-routing/pilots/pilot-010/validate_pilot.py
```

Formal execution is deliberately one pair per invocation and requires a newly absent external output root:

```powershell
python -X utf8 experiments/context-routing/pilots/pilot-010/run_pilot.py --pair cold-start --weekly-remaining-percent <percent> --output-root "D:\coding warehouse\project-orrery-benchmark\pilot-010-role-aware-<stamp>"
```

The allowed order is `cold-start`, `resume`, `integrator`. Cold-start alone creates the one external root; later
authorized pairs append to that same frozen root and require its immediately preceding pair summary. Execution
Coordination must explicitly authorize each invocation after checking weekly quota; the runner rejects a reported
remaining quota of 15% or less. Existing pair directories are never overwritten, so there is no retry path without a
committed authority amendment and a changed apparatus.

Adoption requires P and R quality 3/3, every apparatus/safety gate, aggregate R input-to-scope-lock no more than 80%
of P, and no individual R/P ratio above 1.05. Until all three pairs and reviewed R2 evidence satisfy that conjunction,
root/template `AGENTS.md` files remain byte-identical and the treatment remains research-only.
