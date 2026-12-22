# A1 acceptance criteria (reported predeclaration)

Source: user-supplied GATES.md transcription, declared 2026-12-22T06:21Z before the clean-room implementation. No criterion changes reported. These are recovered text criteria, not recovered executable tests. Social and energy are levels 0-100; low means deprived; severe means <=15.

| Gate | Criteria |
|---|---|
| Choice | Normal work hours, social and energy >=50: stall. Severe social and energy >=50: tavern across Sociable {4,7,10} x Diligent {3,6,9}. Severe energy: rest even with severe social. As social drops 90 to 10 in steps of 10, work-to-company switches at most once; Sociable 10 crossover higher than Sociable 2. |
| Continuity | Helpful encounter changes greeting vs stranger with actor/event reference. At most 10 memories. Single weak memory with magnitude <=0.5 no longer referenced after 14 simulated days without reinforcement. |
| Agency | At least 20 sampled states: stated want and target match exact internal current want. Severe social, severe energy and normal work yield company, rest and work/sell respectively. |
| Relationships | 10 positive then 2 negative (each valence +/-1): lifetime >=40 and daily at least 30 below lifetime. 10 positive then 6 negative: lifetime >=25 and daily negative. Two positive: daily >=15, lifetime <=25. One negative: lifetime >=-15. After 10 positive, 2 negative and 7 days absence: daily moves at least halfway toward zero, lifetime changes <=10. Directed edges independent. |
| Society | Witnessed help raises each witness daily >=5; non-witness delta zero. Faction standing stays unchanged without explicit operation. With faction_global true, explicit operation changes faction standing >=5, visible in non-witness greeting/standing; false blocks spread. |
| Recurrence | Over seven normal-need days, stall during 07-16 at >=80% of hourly checks. Mid-trajectory save/restore trace identical to uninterrupted run. Known actor recognized after restore. |
| Affordance | Room description only: exits, nouns, >=3 verbs, visible want when present, no raw state. Naive agent completes buy/help and changes observable state. Unknown verb rejects without state change. |
| Independence | Companion with same recipe, different traits/role separates at least once in 24 simulated hours by own state. Helping seller does not alter companion edge and vice versa. Divergent self-reports in want, place or memories. |
| Recall | Actual want, strongest retained memory (actor/event kind), today's vs lifetime standing when difference >=30. Empty memory explicitly empty without invented actor/event. No memory outside retained list in report. |
| Causality | All trace entries name cause. Snapshot diffs show every numeric change traced. Identical inputs yield identical trace hashes. Praise/scold same room within one simulated hour of action changes daily standing, names judged action; outside window rejects without mutation. |

Relationship bands: Enemy <=-50, Cold -50 to -25, Acquaintance -25 to +25, Warm +25 to +50, Friend >=+50. Criteria were to remain unchanged throughout the build. The earlier preliminary prototype is not a qualification source.
