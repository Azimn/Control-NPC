# Flower girl research archive (Lark Vessey / A1)

This branch preserves the classical flower-seller work discussed on 22 December 2026, separate from the native C99 Iris/Pax simulation inherited from Control-NPC. The inherited research head is 8e54ff266a8154d9873534f2664125a07ec5b77f. No existing implementation or production branch is replaced.

| Artifact | Status |
|---|---|
| [Original design specification](spec/Minimal%20NPC%20Recipe.html) | Original October 4 HTML supplied in the conversation |
| [Preliminary prototype](archive/preliminary/) | Exact recoverable Python files from the earlier flower-seller-a1.zip; not the frozen qualified A1 |
| [Acceptance gates](GATES-reported.md) | Transcription of the predeclared clean-room criteria supplied in the conversation |
| [Qualification and ablation evidence](A1-EVIDENCE.md) | Reported clean-room 10/10 and six ablations; source and manifest not recovered |
| [Comparative research protocol](COMPARATIVE-LAB.md) | Proposed, not ratified or executed |
| [Pretorius 2015 transfer brief](PRETORIUS-2015.md) | Recipient-first donor integration requirements |

Run the earlier prototype with Python 3 from archive/preliminary: `python3 evaluate.py`. It is an archival fixture: the intact run reproduced 112/120 assertions, with Affordance and Independence each 8/12, eight gates 12/12, zero LLM calls. The reported clean-room implementation is a DIFFERENT artifact, with a separate frozen manifest and ablation harness. Do not claim the recovered ZIP is that qualified source.

The next essential recovery is the exact clean-room directory classical-flower-seller, including source, GATES.md, RESULTS.md, FREEZE-MANIFEST.sha256, tests and ablation/ files. Verify hashes before and after rerunning; preserve the original files untouched. Do not regenerate a manifest and present it as the original. If the original is unavailable, any reconstruction needs a new name and fresh qualification.

The preliminary archive was rerun in this update: 8,760 simulated hours in approximately 2.24 seconds, Python process peak RSS 11,520 KiB, traced peak allocations 6,467 bytes, checkpoint 339 bytes. The trace was cleared between simulation steps. This is not real-time 24-hour autonomy or whole-archive cost evidence.

This archive makes the conversation's evidence and next steps discoverable on GitHub. No live inhabitants, certified Pretorius V1.0, frozen clean-room A1 files or existing Control-NPC simulation code were modified.
