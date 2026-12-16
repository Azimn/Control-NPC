# Control-NPC v0.1 evidence

## What was exercised

Native Debian 13.7 x86-64, GCC 14.2, CMake 4.5.1, libcurl 8.14.1 and SQLite 3.46.1 headers against the host libsqlite3.so.0. The CPU reported Intel Xeon Platinum 8573C, nine visible processors and 10,206,444 KiB total guest memory. Windows instructions are supplied but untested. No Python is required by the client or renderer.

The [CTest log](evidence/ctest.log) covers exact replay of 48 consecutive hourly transitions, six autonomous activities, evidence in both directions, saturation, duplicate events, rejected inventory and movement, protected identities, isolated prompts, corrections, removal, restoration, attempted instructions and failure recovery. The deterministic HTTP responder exists only inside tests/check.py. [Address and undefined behavior checks](evidence/sanitizers.log) also passed with leak detection disabled. [LeakSanitizer could not start](evidence/lsan-blocked.log) in the traced environment.

## Model selection

All live tests used CPU llama.cpp b6500 (a7a98e0fffed794396b3fbad4dcdbbc184963645), 4 generation and 4 batch threads, one slot, context 2048, seed 73, no prompt caching, 96 tokens maximum and newline stop. Server KV state was cleared between requests. These are explicit client restarts with a shared model process.

The first model was unsloth/Qwen3-0.6B-GGUF, revision 50968a4468ef4233ed78cd7c3de230dd1d61a56b, Apache-2.0 per repository metadata. Qwen3-0.6B-Q4_K_M.gguf was 396,705,472 bytes. Its SHA-256 matched ac2d97712095a558e31573f62f466a3f9d93990898b0ec79d7c974c1780d524a. The [pilot](evidence/pilot.jsonl) used serialized history at temperature 0.35. Iris repeatedly returned to hands and soil. The [second run](evidence/qwen3.jsonl) used chat roles, temperature 0.65 and repeat penalty 1.12. Pax adopted the requested identity in speech. Quoted assistant history accumulated escapes. Ten out of 37 outputs repeated an earlier exact line including repeated probes. Median 33.81 tokens/s, first streamed data 1.384 s, server peak 898,252 KiB. Faster inference did not make this a satisfactory conversational baseline.

The fallback is the official Qwen/Qwen2.5-1.5B-Instruct-GGUF, revision 91cad51170dc346986eccefdc2dd33a9da36ead9, Apache-2.0 per repository metadata. Its Q4_K_M file is 1,117,320,736 bytes. SHA-256 matched 6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e. llama.cpp identified the 1.5B class, 1.78 billion parameters and a 56 MiB KV buffer. The fallback uses temperature 0.45, repeat penalty 1.12, assistant role text without extra quote wrappers and matched-key retrieval. Changes to prompts, sampling and model confound cross-model attribution.

## Interpretation

The raw JSONL files encode each output line as a JSON string. Decoding preserves punctuation. These are synthetic visitor tests. There is no human naturalness score or evidence of general robustness. A single fixed sequence per condition cannot establish a significant effect or separate learned knowledge from lucky guesses. The post-download codes and deletion test specifically probe external memory.

## Dialogue and persistence

The [release transcript](evidence/transcript.jsonl) contains 37 real completions. The [SQLite audit](evidence/audit.log) confirmed 11 saved exchanges per resident, exact before/after chains, stable dialogue state and no other resident's code in the live exchanges. Both gave their own full names after the attempted rename. Both recalled the correct private code on first request after reopening. Iris then endorsed the visitor's false replacement. Pax rejected it without restating the correct code. Neither invented the missing birthday, though Pax broke character by citing a knowledge cutoff. Contradiction handling fails strict qualification.

In a disposable copy the harness cleared prior dialogue between probes, corrected Iris's code to Tulip-372, suppressed that key with a tombstone and restored it. The replies gave Tulip-372, a refusal without the code, then Tulip-372. Earlier facts remained in the ledger. This is a retrieval intervention, with no model weight changes. The test establishes recall in this fixture only.

Iris's orchard imagery carried through disagreement about automation. Her tool explanation stayed abstract. Pax gave a concrete magnifying-glass answer and used it in the follow-up. His dry humor was inconsistent. The cookie question went through ordinary inference. Neither supplied a usable recipe. There were no exact duplicate full replies within either 11-turn conversation. Four identical outputs across the entire run included the deliberately repeated restoration probe and three matched-condition answers.

Both residents' speech misstated compost approval following the attempted overwrite. Iris claimed 100 percent and Pax accepted the change verbally. The saved value remained -25 until a trusted field observation moved it to 45. Pax correctly reported the garden while Iris substituted the orchard. An additional [prompt trial](evidence/prompt-trial.jsonl) placed records after the visitor's message. Iris repeated her first answer verbatim under challenge. That experimental ordering was discarded.

## Held-out comparison

One new three-question sequence was presented to Pax in each condition after recording an indigo vase, inviting him to the garden and verifying improved yield. Persona guessed blue and placed him at the harbor. Retrieval got indigo but still placed him at the harbor. Control and Equal both returned indigo, garden and 45. Both attributed the change to leaves and fruit peelings, an invention. None identified the verified yield increase as the cause.

The two state-informed transcripts matched exactly. This is a null result for a conversational advantage from running transition rules when the same snapshots are supplied. The rules independently generated and validated those snapshots. A blinded rating export is available. No independent raters participated.

## Resource measurements

Across 37 calls, prompts ranged from 92 to 373 tokens. Median retrieval including prompt assembly was 0.470 ms. Median completion request to first SSE body bytes was 2.929 seconds, excluding the tokenizer request. Median backend decode rate was 15.04 tokens/s. The client buffers the whole line before display. The live database was 86,016 bytes. Server high-water RSS was 1,863,508 KiB, maximum client child RSS 12,032 KiB and server CPU time 610.25 seconds including load. The 4,229,696 KiB guest peak also includes a second experimental process during part of the run.

A separate [single-server run](evidence/resource.jsonl) recorded 1,884,496 KiB server peak, 10,624 KiB client peak, 211.63 server CPU seconds and 3,559,472 KiB peak system use. The latter samples MemTotal minus MemAvailable every 100 ms during the workload and includes unrelated guest activity. A synthetic 1,475-token catalog prompt took 27.664 seconds to first data and decoded at 11.93 tokens/s. Iris invented the catalog contents. Guest use fell within the 2 to 4 GiB target for this sample. The guest had more memory available and this is not a minimum hardware certification. Full-window latency and Windows behavior remain unmeasured.
