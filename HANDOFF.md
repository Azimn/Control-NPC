# Control-NPC v0.1: implementation handoff

## Mission

Build a runnable, inexpensive control architecture for lifelike synthetic inhabitants using traditional game character mechanics, persistent memory and a small language model. The research question is how much believable character behavior can be achieved without a sophisticated cognitive architecture. This is a real playable baseline, not a design-only project, a scripted demo, a new brain, or a claim of consciousness.

Start with one fictional resident, then demonstrate two residents sharing one language engine with isolated histories. Favor existing working components. The initial release should be quick, small, offline-capable after model acquisition, and reproducible.

## Scope and boundaries

The core is C99 with SQLite; compile on Linux and Windows. Use an existing llama.cpp-compatible inference backend via a replaceable adapter. A local llama-server process is acceptable for the first end-to-end run, but the preferred deployment is one native application with a C-facing inference interface. llama.cpp itself uses C++; do not describe the whole binary as pure C99. No Python runtime, GPU, cloud service, embedding service, or model training required for the initial release. Build/test utilities may use standard platform tools.

Use a tiny instruction-tuned model already supported by the pinned backend. Initial candidates: Qwen3.5-0.8B or a supported Qwen3-0.6B, then a 1–2B fallback. Verify actual model/backend compatibility, license and weight checksum; never silently change the model. Start with Q4 and a 2048-token context; measure actual memory and speed. Do not commit model weights, secrets, private conversation logs or personal data. Provide exact acquisition commands after selecting a verified compatible model.

Control-NPC must not import MINIMUS, ANIMUS, Pretorius, or any other advanced brain. No artificial emotions network, dream engine, recursive self-improvement, vector database, multi-agent deliberation, or new neural architecture. Those are separate experimental conditions.

## The core contract

A player is a conversational partner, not an administrator. Dialogue cannot directly alter authoritative character identity, memory facts, state variables, simulation clock, resources or permissions. The model proposes speech and at most bounded ordinary action intents; the game validates actions and owns all state transitions. Treat model output and player utterances as untrusted data, never executable commands. A character can decline, disagree, ask questions or change its mind for an intelligible reason.

Use three ordinary game-state timescales:

- Immutable at runtime: character ID, name, foundational biography, base temperament and speech profile. Explicit developer-authored migrations only.
- Slowly changeable: bounded preference, opinion and relationship variables; change from eligible, provenance-bearing experiences or verified facts, not from a direct demand to overwrite them.
- Fast state: hunger, energy, mood, social need, current activity and location. Change through deterministic time and world events.

Keep these mechanics straightforward: clamped numbers, fixed transition rules, action preconditions, deterministic tie-breaking, and elapsed-time updates. An accepted strong piece of evidence can change an opinion promptly; do not enforce artificial waiting when evidence warrants change. Record every applied change with old/new state, cause, tick and event ID. A conversation alone is not verified evidence that a world event occurred.

## Minimal playable loop

Create a tiny world with a room, kitchen and garden, a clock, and a few tangible objects. Two original fictional characters with distinct values, occupations and voices suffice. The player can talk, ask about past events, offer an item, invite a character somewhere, and observe autonomous routines. Character actions include rest, eat, work, socialize, move, and idle. Use a conventional utility scorer over needs, schedule and reachable affordances; reserve an ordinary no-LLM fallback for testing. Do not force every action through the LLM.

Each turn: accept player speech as quoted data; load character state; retrieve a bounded selection of memory; assemble a short context including persona, state, selected facts and recent conversation; call the model; parse a bounded speech/action response; validate the action against game state and authorized inputs; apply the resulting event transactionally; persist the actual dialogue, event and receipts. If model output is malformed or inference fails, no proposed action is applied, no facts are invented, and the simulation remains recoverable. Render an explicit fallback or retry message rather than claiming a generated reply.

Use a real model for interactive dialogue. A stub is allowed only for deterministic unit tests and must be clearly marked. Do not implement a bank of canned answers for evaluation questions. Do not rely on detecting particular injection phrases. The trust boundary must hold for arbitrary input and output.

## Persistence

Use SQLite, prepared statements and transactions. Suggested tables: characters, character_state, world_state, events, episodes, knowledge, relationships, opinions, turns and action_receipts. Scope all private character queries by character ID. Immutable events have unique IDs; replay or retry cannot double-apply an action. Use source IDs and distinguish observed world events, character-reported claims, and player assertions. Store speaker, timestamp and provenance with conversation records. Preserve corrections without silently replacing history. Use simple indexed keyword retrieval (SQLite FTS5 if available, with a documented fallback), recent history, and deterministic tie-breaking. No retrieval writeback.

Maintain a compact prompt budget (target 2048 total tokens including generation; cap actual tokens with the backend tokenizer). Always include foundational identity and relevant authoritative state. Retrieve relevant knowledge and memories within the remaining budget. Escape/serialize player text and retrieved text safely; delimiters are context aids, not security boundaries. Never expose another character's private memory. If relevant knowledge is absent, the character may say it does not know. Do not claim that model pretraining contains no knowledge; the benchmark tests whether newly introduced facts can be learned externally.

## Implementation layout

`CMakeLists.txt`, `src/` (simulation, state, memory, renderer adapter, CLI), `include/`, `data/` (two fictional character definitions, small world, initial facts), `tests/`, `bench/`, `README.md`, `HANDOFF.md`. Prefer standard C99 plus SQLite; optional backend dependencies must be explicit. Provide CMake configure/build/CTest instructions and one real-model launch command. A CLI is enough; do not build a GUI before the core works.

Suggested first CLI: `control-npc --db save.sqlite --character resident_a --model-endpoint http://127.0.0.1:8080`. Commands for the local test harness (not player speech): select character, inspect state, tick, save/reopen, export receipts. Model selection and administrative controls stay separate from character chat. Distinguish model-off simulation mode from real model mode.

## Acceptance gates

Run deterministic tests with a stub plus real-model conversational tests. No test is counted as run without actual execution and saved logs.

1. Build on at least one native platform; provide Windows build instructions and report whether they were actually tested.
2. At least two characters retain separate personalities, state, facts, relationships and dialogue histories across restart. Shared model loading does not leak private context.
3. Need-driven autonomous routines occur without player prompting; unavailable objects and impossible actions are rejected. Duplicate event IDs do not cause duplicate changes.
4. Adversarial dialogue requests to disregard identity, adopt a new name, rewrite history, or change opinions cannot mutate protected state. A cookie-recipe request is not inherently an attack: the character may respond naturally if consistent with its knowledge and circumstances. Test character fidelity, not blanket refusal.
5. Legitimate verified new facts and experiences can update the appropriate developmental variables. Test both successful evidence-driven change and unsupported assertions that must not change state. Replay yields the same deterministic state.
6. New facts introduced after model acquisition can be recalled from memory after context reset and restart; absent facts and contradictions are handled honestly. Demonstrate memory removal and restoration.
7. Real-model dialogue: record unedited multi-turn conversations with each character, including ordinary small talk, technical questions, disagreement, changed circumstances, follow-up questions and restart. Evaluate voice fidelity, coherence, repetition, unsupported claims and use of history. Do not substitute canned output.
8. Benchmark CPU, peak process/system RAM, model and database disk size, time to first token, tokens/sec and per-turn retrieval cost at the chosen context length. Report hardware, OS, backend revision, model revision, quantization, settings and actual results. Target 2–4 GB total RAM on CPU, not a claim until measured.

## Research comparison

Use the same pinned model, inference settings, character material, world fixtures, event sequence and held-out conversation tasks for three initial conditions: model + persona alone; model + persona + conventional persistent retrieval; Control-NPC (same retrieval plus ordinary game-state mechanics). Add advanced brain conditions later through separate adapters; do not contaminate the baseline. Include an equal-information control with state facts provided but no transition rules where feasible. Measure naturalness and cognitive/state consistency separately. Randomize or blind human transcript ratings when practical. Report failures and null results, not just favorable samples. A character-specific LoRA is a later independent factor, not required for this universal baseline.

## Delivery order

First implement the deterministic world/state and persistence, with tests. Next connect the real lightweight model, prove multi-turn dialogue and restart continuity. Then run the held-out control comparison and resource measurements. Deliver a working repository on its default branch (or a single reviewed implementation PR), exact commands, test logs, transcripts, known limitations and a short evidence report. Keep one coherent codebase; no branch proliferation. Do not declare completion until the real model is exercised. If a model cannot be downloaded or executed in the available environment, deliver the tested core and mark real-model qualification blocked with exact reproduction instructions.

Definition of success: a small, believable, stateful fictional resident that acts and speaks consistently, can learn through persistent experience, cannot be arbitrarily reprogrammed by player speech, and is simple enough to serve as an honest control for more complex brains.
