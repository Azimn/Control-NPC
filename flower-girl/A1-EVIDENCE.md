# Clean-room A1 qualification and ablation

Evidence status: user-supplied reports dated 2026-12-22. The exact clean-room source, frozen hashes, raw tests and ablation JSON are not available in this workspace. No independent rerun of this version occurred. Do not attribute this evidence to archive/preliminary, which is a different implementation.

Architecture: eight core variables (Sociable, Brave, Diligent, Kind, Social, Energy, Mood, Faction ID); role and faction-global flag; current want/target; ten bounded valenced memories; sparse directed relationships. Six mechanisms: need-driven autonomy, keyword speech with memories/wants, two relationship clocks, witnessed and explicit faction consequences, mood decay, recurrence/schedules. Python standard library only, no network or language model, per report.

| Gate | Reported result |
|---|---|
| Choice | Pass; severe social selects company 9/9 trait combinations; severe energy selects rest even under severe social; monotonic; crossover 46 vs 9 for Sociable 10 vs 2 |
| Continuity | Pass; recognition, ten-memory cap, weak memory fades after 14 days |
| Agency | Pass; 27/27 exact wants |
| Relationships | Pass; 10+/2- daily 12/lifetime 46; 10+/6- daily -82/lifetime 38; 2+ daily 18.8/lifetime 10; 1- lifetime -2; seven-day recovery daily 12 to 0.1, lifetime 46 to 39 |
| Society | Pass; witness delta +8, non-witness 0, explicit faction path only |
| Recurrence | Pass; 96.8% stall presence in scheduled window; restart replay and recognition |
| Affordance | Pass; 11 verbs, unknown verb no-op |
| Independence | Pass; baker companion separates autonomously in 24h, independent social edges |
| Recall | Pass; actual want, strongest memory, relationship distinction; empty memory grounded |
| Causality | Pass; 167 trace entries, all caused, complete snapshot audit, deterministic hash, late praise rejected |

Reported test command: python3 -m unittest discover tests (7 tests passed). Frozen manifest verified before/after six ablations; ablation plan declared before running; intact 10/10 under same harness; no retuning.

| Ablation | Gates | Gates lost |
|---|---:|---|
| Intact | 10/10 | None |
| Need-driven autonomy off | 7/10 | Choice, Agency, Independence |
| Memory/want keyword speech off | 3/10 | Continuity, Agency, Society, Recurrence, Affordance, Independence, Recall |
| Single relationship clock | 8/10 | Relationships, Recall |
| Witness/faction consequences off | 9/10 | Society |
| Mood decay off | 10/10 | None |
| Flat schedule | 9/10 | Recurrence |

Autonomy ablation: severe-social company choice 0/9, crossover absent, all wants work, stall 100%, companions fail to separate. Speech ablation leaves internal state intact; seven failed measurements share the same interface and are not seven independent cognition losses. Single clock gives 10+/2- daily=lifetime +37.9; 10+/6- both -64.1; one insult lifetime -25.5; two positives lifetime +28.1. Witness delta becomes zero and faction propagation vanishes. No-decay mood remains -8 at 48h vs -0.15 intact; no gate outcome moves (decay ablated, not mood existence). Flat schedule stall presence 60.3% vs 96.8%, Sociable crossovers 62/35 vs 46/9.

Calibration findings: cubic need deficit pressure passed hard trait corners where tested linear/quadratic formulations did not. Work_base 45 or company_signal 0.8 broke Choice at Sociable 4/Diligent 9. Relationship clocks use asymmetric steps, daily +10/-25 with Kind weighting, lifetime +5/-2, daily proportional overnight decay, lifetime drift <=1/day. Lifetime-positive 3 fails the +40 threshold; daily-negative 15-35 robust to separation test. These are donor findings, not universal parameters.

Stress: 30 days, square 384h, home 160h, tavern 144h, nursery 32h; bounded needs, mood neutral. 510 +/- sequences through length 8 preserve relationship invariants; 452 acquaintance, 47 warm, 11 pleasant stranger. Brave 9 stands ground, Brave 2 withdraws; Kind 10 price 5 vs Kind 0 price 10.

Limitations: weekly trait washout (Diligent 9 vs 2: 88 vs 89 square hours; Sociable 10 vs 1: 90 vs 88); companion phase-lock after seven days; template-thin speech, no demonstrated open-domain follow-ups or natural extended dialogue; weak mood effect, refusal threshold -60 rarely reached. Five of six tested mechanisms load-bearing under declared gates. Treat mood-decay null as a finding. The earlier prototype 112/120 is independently rerunnable but not the qualified A1.

Recovery requirement: recover exact GATES.md, RESULTS.md, ABLATION.md, FREEZE-MANIFEST.sha256, tests, source, ablation/ABLATION-PLAN.md, run_ablations.py and ablation_results.json. Verify and publish the original artifact without edits; rerun its gates/ablations in isolated storage before claiming independently reproduced qualification.
