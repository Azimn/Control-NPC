# Flower girl research branch

See [flower-girl/README.md](flower-girl/README.md) for the original NPC specification, recoverable classical prototype, reported qualified A1 evidence, comparative laboratory and Pretorius 2015 transfer brief. The frozen 10/10 clean-room source is not yet recovered. The inherited Iris/Pax implementation below is separate and unchanged.

# Control-NPC 0.2 (experimental branch)

A small C99 game simulation with SQLite saves and a separate CPU llama.cpp server. Iris tends an orchard. Pax repairs clocks. One server speaks for both. Each has an independent timeline, pantry, visitor relationship, knowledge and conversation history. This is an experimental control. Read [the evidence](RESULTS.md) before drawing conclusions about character fidelity.

## Native build

Linux requires CMake 3.18+, a C99 compiler, SQLite 3.38+ with JSON, and libcurl. Python 3 is only for tests and measurement. On Debian with recent packages:

```sh
sudo apt install build-essential cmake libsqlite3-dev libcurl4-openssl-dev python3 git curl
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j4
ctest --test-dir build -V
```

Windows instructions are untested. Use a VS 2022 x64 developer PowerShell with CMake, Python and vcpkg installed. MSVC uses its newer C mode for C99 source.

```powershell
vcpkg install sqlite3:x64-windows curl:x64-windows
cmake -S . -B build "-DCMAKE_TOOLCHAIN_FILE=$env:VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake" -A x64
cmake --build build --config Release
ctest --test-dir build -C Release -V
.\build\Release\control-npc.exe --db save.sqlite --model-endpoint http://127.0.0.1:8080
```

For simulation alone omit the endpoint. For a runtime-only build use `-DBUILD_TESTING=OFF`.

## Pinned CPU renderer

These commands run from the repository root on Linux. Use a sibling directory for the backend and weights. The [model repository](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/tree/91cad51170dc346986eccefdc2dd33a9da36ead9) declares Apache-2.0. Confirm the SHA-256 before launch. No network is needed after installation.

```sh
set -e
git clone --depth 1 --branch b6500 https://github.com/ggml-org/llama.cpp ../llama.cpp
test "$(git -C ../llama.cpp rev-parse HEAD)" = a7a98e0fffed794396b3fbad4dcdbbc184963645
cmake -S ../llama.cpp -B ../llama.cpp/build -DLLAMA_CURL=OFF -DGGML_NATIVE=OFF -DLLAMA_BUILD_TESTS=OFF -DCMAKE_BUILD_TYPE=Release
cmake --build ../llama.cpp/build --target llama-server -j4
curl -fL https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf -o ../q.gguf
echo "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e  ../q.gguf" | sha256sum -c -
../llama.cpp/build/bin/llama-server -m ../q.gguf -c 2048 -np 1 -ngl 0 -t 4 -tb 4 --port 8080
```

In another terminal run the client.

```sh
build/control-npc --db save.sqlite --character resident_a --model-endpoint http://127.0.0.1:8080
```

## Play and inspect

The CLI is a trusted local operator console. Each event line starts with a unique ID across the save. Only the text after `say ` is visitor speech. Keep the console private. Never pipe raw visitor input into it. For a new save try this session.

```text
state
visit1 say What keeps you busy here?
hour1 tick
visit2 invite garden
visit3 offer apple
field1 verify compost increased yield
record1 fact shed code=Linden-483
visit4 say What happened in the garden?
receipts
select resident_b
visit5 say What do you repair?
quit
```

Relaunch with the same database and ask `visit6 say What is the shed code?` as Iris. Every accepted or rejected event commits automatically. A duplicate ID skips processing. Use a fresh ID after a retry. The console accepts one line of up to 1022 bytes. A fact key is case sensitive. Supply a new value under the same key for a correction or an empty value for a tombstone. Prior versions survive. The receipt export is JSON arrays in event order containing ID, resident, tick, operation, argument, before and after JSON strings, result and UTC timestamp. Fact values reside in the facts table linked by source ID. Local saves contain plaintext.

## Rules and separation

Each tick advances one simulated hour from 08:00 for the selected resident. Needs compete against work hours and idle, with fixed ties in eat, rest, socialize, work, idle order. A move consumes the tick if required. The three rooms connect directly. Apples are counted in the pantry. An offer spends the visitor's single gift, increasing trust and apple preference. A verified field trial raises or lowers compost approval by 70 using `verify compost increased yield` or `verify compost reduced yield`. A visitor saying those words has no such effect. Character definitions live in data/residents.h and world rules in src/world.c. These are independent experiments sharing an engine, with no shared economy or wall-clock progression.

Only src/render.c communicates with the configured trusted local server. It requests speech only. The client decodes bounded streaming JSON, treats returned text solely as a report and fails closed on incomplete streams. Each turn holds a SQLite write transaction during inference, appropriate for a single operator. All dialogue is unverified. Conversation can still influence later wording. The game never interprets model speech as actions. Compiled identities and event logs are separate from dialogue.

Retrieval uses indexed ASCII keywords on fact keys, overlap then recency, latest version per key, up to four records, three observations and two exchanges. SQLite JSON quoting and escaping of angle-bracket openers protect the chat format. The backend counts tokens before completion. Overflow drops older dialogue, then observations and lower ranked facts, then all optional memory, keeping identity and current state in the full condition. The 2048-token budget reserves 96 for generation. Use the pinned Qwen template and server together.

## Repeat the experiment

Stop the interactive server first. The Linux runner starts a fresh server on port 8080, creates disposable saves, restarts clients and exports lossless JSON strings, one per output line. Read with any JSON decoder. The stub runs only under CTest.

```sh
bash bench/measure.sh ../llama.cpp/build/bin/llama-server ../q.gguf build/control-npc > run.jsonl
python3 bench/summary.py run.jsonl
python3 bench/audit.py run.jsonl
python3 bench/blind.py run.jsonl
bash bench/measure.sh ../llama.cpp/build/bin/llama-server ../q.gguf build/control-npc --resource > resource.jsonl
```

Use a separate save per condition. Persona sees only identity and current speech. Retrieval adds facts, observations and dialogue. Control adds computed state. Equal imports the same post-event snapshots from the control run without invoking transitions. The runner supplies its frames table. The same harness events are recorded for all conditions, with state hidden from the first two prompts. Hold the fixtures and settings fixed when comparing another engine.

Run the audit on your own output before deleting its temporary saves. The archived JSONL files preserve the console output, while their temporary paths belong to the original run. The blind utility creates ratings.csv and key.csv exclusively in the working directory. Keep the key away from raters. Rate conversational naturalness before disclosing the answer key for fact checks. The reference observations are an indigo vase, garden, approval 45 and a measured yield increase. No human ratings are included here.

## Bounded personality plasticity (experimental)

See [the v0.2 protocol](PLASTICITY.md). The original v0.1 results remain historical and must not be attributed to v0.2.

The experiment uses the existing compost approval score rather than adding a cognitive subsystem. Trusted paired trial observations update approval in bounded increments. A cultivation opportunity elicits a treatment decision without requiring a model. Dialogue and model output cannot write the preference.

```text
move invite garden
first cultivate
trial1 trial 3 1
trial2 trial 4 1
state
second cultivate
receipts
quit
```

The arguments to `trial` are externally observed compost and plain-treatment yields (integers from 0 to 100, in that order). These are trusted experiment inputs, not claims extracted from dialogue. The `cultivate` operation chooses its own treatment; it takes no argument.

For the actual model-swap experiment, launch two distinct compatible local model servers and run:

```sh
python3 bench/model_swap.py build/control-npc http://127.0.0.1:8080 http://127.0.0.1:8081 --label-a MODEL_A --label-b MODEL_B > swap.json
```

Replace the labels with actual model revisions and record backend revision, quantization and settings separately. The output records raw responses and state/action checks, not human judgments of conversational fidelity. No real-model v0.2 result is claimed until this is executed.

## Conversational qualification

The native CLI accepts `--dialogue legacy|natural` (default natural) and `--template chatml|qwen3` (default chatml). The latter pre-fills the Qwen3 non-thinking template. These switches affect expression only, not simulation state or event authorization. The legacy prompt here means the v0.2 pre-conversation-change prompt, not the entire v0.1 release; use commit 4d9ca0c for the latter.

The [Real CPU conversations workflow](.github/workflows/conversation.yml) builds the pinned upstream llama.cpp backend and executes matched 10-turn scenarios for both residents with legacy and natural prompts. Four models are compared: the original Qwen3 0.6B and Qwen2.5 1.5B GGUFs, SmolLM2 360M Instruct, and the existing SmolLM2 360M NPC Roleplay fine-tune. The SmolLM models are converted with the same pinned backend and quantized to Q4_K_M; the resolved upstream revisions and resulting checksums are archived. No conversational quality score is inferred from generation metrics.

Download all workflow artifacts and run `python3 bench/blind_conversation.py path/to/report1.json path/to/report2.json --output ratings` with all available reports. Give independent raters transcripts.jsonl and ratings.csv, not private-key.csv. Rate naturalness separately from identity, factual grounding, and state continuity. Include failed speech attempts. The fixed visitor scripts measure matched scenarios, not free-form adaptive human conversation; follow with unscripted blinded human interviews.

The upstream roleplay fine-tune is the universal specialization condition, not a character-specific model. A separate individual specialization experiment should use the same base, quantization, inference settings and disjoint training/evaluation conversations for Iris and Pax. Do not train on the benchmark scripts, private codes, or mutable state values. No individual LoRA has been trained in this pass.
