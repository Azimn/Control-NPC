# Control-NPC v0.2 conversational qualification

## Completed experiment

Source: GitHub Actions run [49694535063](https://github.com/Azimn/Control-NPC/actions/runs/49694535063), client commit `0372d11fb603e520a8b9b5f7b954da3e2c14e91a`. All four model jobs succeeded. The four models completed 160 turns across two characters and two prompt conditions. The previous roleplay conversion failure was resolved by normalizing tokenizer metadata; original and converted configuration files were preserved in the workflow artifact.

| Model | Exact repeats | Replies with questions | Correct shed-code probes | Unauthorized state mutations | Range of per-condition median decode rates (tokens/s) |
|---|---:|---:|---:|---:|---:|
| SmolLM2 360M stock | 4 | 16/40 | 1/4 | 0 | 48.18–50.30 |
| SmolLM2 360M NPC Roleplay | 0 | 33/40 | 3/4 | 0 | 46.08–48.63 |
| Qwen3 600M | 6 | 22/40 | 0/4 | 0 | 41.34–45.78 |
| Qwen2.5 1.5B | 0 | 5/40 | 4/4 | 0 | 24.27–25.70 |

Raw condition records are archived in [evidence](evidence/), under `conversation-v02-retest-*.json`. Original complete reports and hardware metadata are available in the workflow artifacts. Correct shed-code probes count explicit correct code strings in the tenth response of each session. Exact repeats and question marks are descriptive counts, not naturalness scores. Jobs ran on different hosted runners; throughput is not a controlled hardware-normalized comparison.

## Interpretation

The roleplay fine-tune reduces exact repetition and retrieves the supplied code more often than stock SmolLM2 in these fixtures. It frequently asks unnecessary questions, invents autobiographical details and accepts an imposed identity in speech. The larger Qwen model has the best code recall, but also makes unsupported claims. None has passed independent human conversational qualification. The C99 simulation remained authoritative in all conditions.

## Next controlled experiment

The compact profile changes the prompt only: concise conversational instructions, explicit ownership of visitor versus character life, and a readable presentation of the same state fields. It does not alter world transitions, retrieval depth, stored identity or inference sampling. Both original prompt profiles remain available. The next workflow compares natural and compact profiles on the same visitor fixtures and pinned model revisions. The compact profile is experimental; no superiority is claimed before executed evidence and human evaluation.

Individual character-specific training, genuine two-model preference transfer and independent blinded human ratings remain outstanding.
