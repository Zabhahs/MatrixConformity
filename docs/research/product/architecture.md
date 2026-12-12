# Architectural requirements: the Homunculus, paid tiers, the daily loop, journaling and the ports

Analysis for the owner's request of 2026-12-12 (`docs/VISION.md`, second statement: "Analyze
architectural requirements"). This document changes no code and no other file. It reads the repository
as it stands on 2026-12-12 and the three reports in `docs/research/daily-practice/`
(`progression.md`, `exam-flow.md`, `ux-audit.md`), which it builds on and does not repeat.

**How claims are marked.** Every number carries one of these marks:

| Mark | Meaning |
|---|---|
| **[R]** | Read from this repository (file and line or section given). |
| **[M]** | Measured in this repository by an earlier report (cited). |
| **[S]** | Sourced from Anthropic's API reference as loaded in this session (the `claude-api` skill, model table cached 2026-11-03). |
| **[K]** | From the author's general knowledge of platforms and law, current to roughly mid-2026. Not checked against the live source in this session; verify before relying on it. |
| **[E]** | An estimate, with its basis stated. To be replaced by a measurement (section 7 says how). |

**Terms used throughout.**

- **Homunculus**: the "dwarf in the flask" character (`TODO.md` §7, "a helper daemon"), the
  conversational companion the owner wants behind a paid tier.
- **Hosted LLM**: a large language model run by a provider and called over an API.
- **SLM**: a small language model (roughly 0.5 to 8 billion parameters) that can run on a phone, in a
  browser, or on one modest server GPU.
- **Tuning / fine-tuning**: further training of a model's weights on examples. **LoRA**: a small add-on
  set of weights (an *adapter*) trained instead of the whole model.
- **Context**: everything sent to the model for one reply: instructions, the user's data, the
  conversation so far. Measured in **tokens** (about three quarters of an English word each).
- **Prompt caching**: the provider stores a repeated prefix of the context, so later requests that
  start with the same bytes are billed at a fraction of the input price.
- **Gather**: the Yesod gather (`modules/descent/`), the only inlet from which outputs may read profile
  values (`docs/audit/architecture-council/resolution.md` §2). The Homunculus is an output and is bound
  by the same rule.
- **Entitlement**: the server's record of what an account may use (a tier, a feature, a quota).

Project rules respected here: no unordained rules, guardrails or disclaimers are proposed for the
product (`CLAUDE.md`). Where an outside party imposes a requirement, it is stated in §2.5 as a fact of
the environment with its source and what it constrains, and the choice is left to the owner (§8).
Recorded owner decisions bind the design: scores are never shown on screen; self-harm is handled in the
analysis only (`TODO.md` §2).

---

## Summary

1. **The Homunculus should be a server-side character service that calls a hosted LLM**, behind a
   provider-neutral interface, with the character's stance kept as versioned data in the repository and
   the user's context assembled from the gather, insights, the daily sky, journal retrieval and
   conversation memory. A local SLM is not recommended now: the context the character needs per turn
   (about 8,000 to 14,000 tokens, §1.5) does not fit the on-device models' windows, device coverage is
   partial, and tuning a small model to this character costs more in data and upkeep than prompting a
   hosted one. At a typical usage level the hosted cost is about $0.09 to $3.60 per active user per
   month, depending on the model class (§1.8). The hosted option sends personal data of the most
   sensitive kind to a processor; that is the main cost of the recommendation, and §1.9 and §2.5 say
   what it requires.
2. **"Distilling the profile into its weights"** would mean one adapter per user, retrained as the
   profile changes: about $15-25 per user per retraining (generated dialogues plus GPU time, §1.10),
   every few days in the daily loop, plus adapter serving, and facts in weights cannot be cited or
   corrected in place. A per-user profile
   digest kept in a cached context prefix gives the same "speak to your soul" effect for a fraction of
   a cent per turn (§1.10).
3. **Paid tiers** need a provider-neutral entitlement table enforced on the server, with web checkout
   first and in-app purchase added only when the app ships in a store (§3).
4. **The daily loop** is mostly buildable on what exists. The new pieces are the tree-of-life endpoint
   and renderer poses, the card "hands", and a horoscope composer that writes only from computed facts
   (§4).
5. **Ports**: stay on the Python server, move its stores to managed PostgreSQL at launch (already
   supported), ship the web app as an installed PWA first, and keep a Capacitor-style wrapper as the
   route into the stores. Build an API-first, auth-abstracted, storage-abstracted server now so no door
   closes (§6).
6. **Two risks come before money changes hands**: the Swiss Ephemeris licence (AGPL or a paid
   professional licence; §7, risk 1) and the conflict between the owner's self-harm ruling and the
   laws and provider policies that apply to companion chatbots (§2.5, §7 risk 2).

---

## 1. The Homunculus

### 1.1 What it has to do

From the owner's words (`docs/VISION.md`, `TODO.md` §7):

- converse with the user in a fixed character (a homunculus in a flask, FMAB-inspired);
- know the user: profile, insights, the day's sky, journal entries, past conversations;
- press on what the user's replies reveal, to stimulate growth, with positive reinforcement and
  grounded advice (§2 treats this as an engineering requirement);
- explain the interface (the original "helpdesk" role in `TODO.md` §7);
- be a paid feature, so its use must be metered and gated (§3).

### 1.2 What "local" can mean

| Option | Where the model runs | Who pays for compute | Personal data leaves the device? |
|---|---|---|---|
| A. On the phone (native) | Inside a native or wrapped app, through a platform model or a bundled runtime | The user's battery | No (unless the app syncs it) |
| B. In the browser | WebGPU or WebAssembly in the page or installed PWA | The user's battery | No |
| C. Self-hosted on the server | A GPU server the project rents | The project | Yes, to the project's own server (not to a third party) |
| D. Hosted LLM | A provider's API | The project, per token | Yes, to the provider as a processor |
| E. Hybrid | A small local or self-hosted model for cheap, frequent turns; a hosted model for deep turns | Both | Depends on the route |

### 1.3 Cost of each local option today

All figures below are **[K]** or **[E]** unless marked; they are the right order of magnitude for a
decision, and §7 lists the spike that replaces them with measurements.

**Model size and download.** A model's download is roughly its parameter count times bits per weight.
At 4-bit quantisation: 1B parameters ≈ 0.6 to 0.9 GB, 3B ≈ 1.7 to 2.3 GB, 8B ≈ 4.5 to 5 GB **[K]**.
For comparison, the whole renderer, shaders and scene payload today is about 1.1 MB **[M]**
(`ux-audit.md` §2.5: renderer ≈ 320 KB, shaders ≈ 96 KB, scene up to ≈ 740 KB). A local model is
three orders of magnitude larger than everything else the app downloads.

| | A1. Platform model (Apple Foundation Models; Android Gemini Nano) | A2. Bundled runtime on the phone (llama.cpp / MLC class, 1-3B) | B. Browser (WebGPU, WebLLM / transformers.js class, 1-3B) | C. Self-hosted GPU (7-9B) |
|---|---|---|---|---|
| Download to user | none (ships with the OS) **[K]** | 0.7-2.3 GB, once **[K]** | 0.7-2.3 GB, cached by the browser; can be evicted (iOS: storage of a site not opened for 7 days can be cleared, `ux-audit.md` §6) | none |
| Memory | managed by the OS | 1-2.5 GB resident **[E]**; iOS apps above a few GB are killed without a special entitlement **[K]** | the same, inside a tab; iOS Safari tabs are killed under memory pressure **[K]** | 16-24 GB GPU memory **[K]** |
| Context window | Apple's on-device model: about 4,096 tokens **[K]** | 4k-32k configurable, but long contexts cost memory and prefill time **[E]** | as A2, tighter memory | 8k-128k **[K]** |
| Speed | Apple reported ≈ 0.6 ms per prompt token and ≈ 30 tokens/s output for its ~3B model on iPhone 15 Pro **[K]** | mid-range Android: prefill 50-150 tokens/s, output 8-20 tokens/s for 3B **[E]** | below A2 on phones; usable on laptops **[E]** | 1,000-3,000 output tokens/s aggregate across users for an 8B model on one 24 GB GPU with batching **[E]** |
| First-token latency at an 8k-token context | about 5 s on the best iPhones if the window allowed it **[E]**; does not fit a 4k window | 50-160 s at 50-150 tokens/s prefill **[E]** | worse than A2 | 0.3-1 s **[E]** |
| Battery | sustained inference draws several watts **[K]**; a 10-turn conversation ≈ 1-3 % of a phone battery **[E]** | as A1 or worse | as A2 | none on the device |
| Device coverage | Apple: iOS 26 and Apple Intelligence devices only (iPhone 15 Pro and later) **[K]**. Android: a short list of recent flagships **[K]** | phones with ≥ 6-8 GB RAM for 3B **[E]** | WebGPU: Chrome desktop and Android (since 2023-24), Safari 26 including iOS (2025), Firefox on Windows (2025) **[K]**; plus enough GPU memory | all users |
| Custom character tuning | Apple: custom adapters through Apple's adapter toolkit, retrained for every new OS model version **[K]**. Android: limited **[K]** | full control (LoRA or full fine-tune) | full control | full control |
| Operations | none | app size, model updates, crash triage across devices | cache management, GPU blocklists | GPU hosting, scaling, monitoring, model serving |
| Cost to the project | $0 | $0 per turn | $0 per turn | ≈ $500-600 per month per always-on 24 GB cloud GPU **[K]**; serves ≈ 1,000-3,000 regular users **[E]** → ≈ $0.17-0.60 per user per month, plus engineering time |

**What this table means for the Homunculus.** The decisive constraint is not speed but context: the
character needs the user's profile digest, the day's sky, retrieved journal passages and conversation
memory in every turn (§1.5, about 8,000 to 14,000 tokens). Apple's on-device model has about a 4,096-token
window, and on Android or in a browser a long context costs tens of seconds of prefill. A local model
could hold the persona but not the person. It would need a server to compress the person into a few
hundred tokens first, and then most of the value is server-side anyway.

### 1.4 Tuning a small model for this character, versus prompting a hosted one

| | Tune an SLM to the character | Prompt a hosted model with the character and the profile |
|---|---|---|
| What makes the character | Weights: a LoRA trained on example dialogues | Text: a character sheet and a stance table in the prompt (§2.1) |
| Data needed | 2,000-10,000 example dialogues in the voice, covering every insight group, sky event and conversational move **[E]**, written by a large model from synthetic profiles and corrected by the owner. The repository already has synthetic profiles (`modules/visualizer/samples/`) and a benchmark preface for synthetic narratives (`docs/modules/intake.md`, first lines) | 10-30 owner-approved example exchanges as few-shot material **[E]**; no training set |
| How it is made | generate dialogues with a large model → owner review of a sample → LoRA training (minutes to hours on one GPU, ≈ $5-50 per run **[E]**) → evaluation → quantise → ship to devices or the server | edit the character sheet and stance table → run the evaluation set (§2.4) → deploy |
| Evaluation | the same evaluation set as the hosted route, plus regression against the previous adapter, plus on-device quality loss from quantisation | the evaluation set |
| Retraining as the product changes | every change to the voice, the stance, the insight catalogue (175 rules today, `docs/modules/insights.md`) or the sky content needs new data and a new run. On Apple's platform model, every OS model update also forces a retrain **[K]** | an edit and an evaluation run |
| Facts | facts in weights drift and cannot be cited; the SLM still needs the facts in context | facts come from context, each with its source id (§2.2) |
| Quality ceiling | small models follow multi-part instructions and hold long context less well **[K]**; "press on what the reply reveals" is a judgement-heavy task | high |
| Time to first version | weeks | days |

### 1.5 How the user's context reaches the character

The character never reads the database. A **context builder** on the server assembles each turn from
sources that already exist or are specified, in a fixed order so the stable parts can be cached:

| # | Block | Source | Exists? | Tokens per turn **[E]** | Changes |
|---|---|---|---|---|---|
| 1 | Character sheet and stance table (§2.1) | new data files, versioned in the repo | no | 2,000-3,500 | per release |
| 2 | Tool definitions (look up an insight, a sky date, a journal passage, a write-up section) | the context builder | no | 500-1,000 | per release |
| 3 | Profile digest: the user's gathered values rendered **as words** (stage names, insight titles and texts, write-up summaries), never scores | `descent.descend()` → `insights_screen()` and the write-up blocks (`server/examrunner/outputs.py`, `modules/writeup/`) | inputs yes, digest no | 1,500-3,500 | when the profile changes (a lesson completes, a birth time is verified) |
| 4 | Today: Babylonian and Jyotish day cards, the day's horoscope, the user's practice state, soul emergence stage | `progression.md` §4 (`sky.py`, `daily_card`), `GET /api/me/today` | specified, not built | 400-900 | daily |
| 5 | Long-term memory: a running summary of earlier conversations and named "threads" the character is following | new `conversation_memory` table, written by a summarising call at the end of a session | no | 300-800 | per session |
| 6 | Retrieved passages: the 3-6 journal entries or past exchanges most relevant to the user's message | full-text search over entries and messages (§1.6) | store yes (intake), retrieval no | 800-2,500 | per turn |
| 7 | The conversation so far in this session | `conversation_message` table | no | 500-4,000, growing | per turn |
| 8 | The user's message | — | — | 30-300 | per turn |
| | **Total input** | | | **≈ 6,000-16,000; typical 10,000** | |
| | Output (reply plus internal reasoning at low effort) | | | 200-800; typical 500 | |

Blocks 1-2 are the same for every user and are cached across users. Block 3 is cached per user and
re-written only when the profile changes. Blocks 4-5 are cached per user per day or session. Only blocks
6-8 are new each turn. On current hosted models the minimum cacheable prefix is 512 tokens **[S]**, so
every block above it qualifies; a cache read costs about 0.05 × the input price on the current Opus and
Sonnet and about 0.1 × elsewhere, a 5-minute cache write 1.25 ×, a 1-hour write 2 × **[S]**.

**Why words, not values.** The owner ruled that scores are never shown on screen (`TODO.md` §2). If
the model sees a score it can say it. The digest is therefore built from the same screen-safe outputs
the UI receives (`insights_screen()` already strips strength, rank, fidelity and inputs,
`server/examrunner/outputs.py:26-38`). This also keeps the Homunculus inside the read rule: it reads
through the gather, like every other output.

**Untrusted text.** Journal entries and imported notes are the user's own words but can contain text
that reads like instructions. They enter the context only as quoted data inside a marked block; standing
instructions go in the system prompt, and mid-session operator changes go as a mid-conversation system
message, which current hosted models support without breaking the cache **[S]**.

### 1.6 Retrieval, storage and streaming

**Retrieval.** Start with full-text search, not embeddings: SQLite FTS5 and PostgreSQL full-text search
are already in use for GeoNames (`docs/modules/server.md` §4.1, §12), so the same adapter covers both
databases. Index journal entries (from `modules/intake`'s normalised records), conversation messages and
the user's own divergence explanations (`consistency.explain`). Rank by text match, recency and whether
the passage is tied to an insight the turn is about. Add vector search (pgvector or a provider's
embedding endpoint) only if the evaluation set (§2.4) shows full-text recall is the weak point.

**Conversation storage** (new migration in `server/examrunner/migrations/`):

| Table | Columns (main) |
|---|---|
| `conversation` | `id`, `account_id`, `started_at`, `ended_at`, `character_version`, `model`, `summary` |
| `conversation_message` | `conversation_id`, `seq`, `role`, `text`, `sources` (JSON: insight ids, sky date, journal entry ids the reply cited), `tokens_in`, `tokens_out`, `cache_read`, `cost_microusd`, `created_at` |
| `conversation_memory` | `account_id`, `kind` (`summary`, `thread`, `fact_from_user`), `text`, `source_message`, `created_at`, `superseded_at` |
| `usage_ledger` | `account_id`, `period`, `feature`, `units`, `cost_microusd` (§3.5) |

Size: a heavy user (600 turns a month, §1.8) writes about 1-2 MB a month **[E]**; storage is not a cost
driver. Conversations are included in `GET /api/me/export` and deleted with the account, like every
other store.

**Streaming.** Replies should appear word by word: time to first word matters more than total time in
a chat. Hosted APIs stream by server-sent events **[S]**. The server must relay the stream to the client.
The current server is the standard-library `ThreadingHTTPServer`, one thread per connection
(`docs/modules/server.md` §1); it can write a chunked response, but long-lived streams tie up threads.
`server.md` §1 already names the step up: Starlette with uvicorn, whose handlers have the same
`(request) -> (status, body)` shape. The chat route is the first route that needs it. The client reads
the stream with `fetch` and a `ReadableStream`, which works in every current browser and in web views
**[K]**.

### 1.7 Hosted model classes and their prices

Prices from the API reference loaded in this session **[S]** (Anthropic first-party rates, per million
tokens, cached 2026-11-03):

| Class | Model id | Input | Output | Cache read | Context | Notes **[S]** |
|---|---|---|---|---|---|---|
| Small, fast | `claude-haiku-5-5` | $0.10 (prompts up to 100k tokens; $0.50 beyond) | $0.50 ($2.50 beyond) | ≈ 0.1 × input | 1M | No server-side fallback when its safety classifier declines |
| Mid | `claude-sonnet-5-5` | $2.00 | $10.00 | $0.10 | 1M | 128k output |
| Large | `claude-opus-5-5` | $4.00 | $20.00 | $0.20 | 1M | 128k output; the API's default model |

Other facts that shape the design **[S]**: cache writes are 1.25 × input for a 5-minute lifetime and
2 × for a 1-hour lifetime, and a read refreshes the timer; Message Batches run asynchronously at half
price (suits the nightly horoscope and the Hod analyser, not chat); cache reads do not count toward
input-token rate limits on most models; current models can return `stop_reason: "refusal"` from safety
classifiers, which the server must handle; some features (message threads, Managed Agents) are not
eligible for zero data retention, and the most capable tier (Fable 5.2) requires 30-day retention.

Other provider classes exist and fit the same interface: other frontier-model API providers, cloud
platforms that resell several providers' models, and open-weight models served by inference hosts.
The context builder and the character files are provider-neutral; only an adapter changes.

### 1.8 Cost to serve per active user per month

**Basis [E].** One turn as in §1.5: 10,000 input tokens, 500 output tokens. Within a session, about
7,000 input tokens are cache reads and 3,000 are new (written to the cache at 1.25 ×). The first turn of
each session is cold (all 10,000 written). Prices from §1.7. Per turn:

| | Haiku-class | Sonnet-class | Opus-class |
|---|---|---|---|
| Warm turn | $0.0007 | $0.0132 | $0.0264 |
| Cold first turn | $0.0015 | $0.0300 | $0.0600 |

Usage levels (sessions × turns per session per month):

| Usage level | Turns | Haiku-class | Sonnet-class | Opus-class |
|---|---|---|---|---|
| Light (4 × 8) | 32 | $0.03 | $0.49 | $0.98 |
| Regular (12 × 10) | 120 | $0.09 | $1.79 | $3.57 |
| Heavy (30 × 20) | 600 | $0.44 | $8.42 | $16.85 |
| Very heavy (60 × 25) | 1,500 | $1.10 | $20.81 | $41.62 |

Add the daily horoscope (§4.1) if it is LLM-written: one call per user per day, about 8,000 input and
600 output tokens, cold. Run nightly in a batch at half price: Haiku-class ≈ $0.02, Sonnet-class
≈ $0.33, Opus-class ≈ $0.66 per user per month **[E]**. The Hod analyser on journal entries is
smaller still: a 1,000-word entry is about 1,500 tokens.

**Pricing tiers against this.** A store subscription keeps 70 % (85 % for small developers, and for
subscriptions after their first year) of the price; card processing on the web keeps about 97 % less a
fixed fee **[K]**. On a $9.99 monthly tier sold through a store, the project receives about $7-8.50. A
heavy user on a Sonnet-class model ($8.42) consumes all of it; on a Haiku-class model ($0.44) about
6 %. So: (a) the model class per route is the largest pricing lever, and should be chosen by the
evaluation in §2.4, not by price alone; (b) conversation must be metered (§3.5), with the quota sized
so the heaviest expected user stays within a chosen share of net revenue; (c) self-hosting (§1.3,
≈ $0.17-0.60 per user) does not beat a small hosted model at these volumes, and adds operations.

### 1.9 Where personal data goes

The data in question is among the most sensitive kinds: answers about sexuality (SOI-R, orientation in
the Anima / Animus routing), autism traits (RAADS-R), borderline and trauma criteria, self-harm items,
exact birth data, and private journals.

| Option | Profile and journal context | Conversation text | Third parties |
|---|---|---|---|
| A / B on device | stays on the device only if the server sends the digest down and nothing comes back; but the profile already lives on the server | on the device | none for inference |
| C self-hosted | the project's server | the project's server | the GPU host as infrastructure provider |
| D hosted LLM | sent to the provider per turn | sent to the provider | the model provider as processor, under its commercial terms and retention settings **[S]**: zero data retention is an arrangement some features are excluded from |
| E hybrid | per route | per route | as D for hosted routes |

Under every option the profile is already on the project's server (it is computed there). The marginal
change from hosting is a second processor. §2.5 lists what the law and the stores require for that.

### 1.10 "Distilled into its weights": what it would take, and the cheaper equivalent

`TODO.md` §7 records the idea that the profile is later "distilled into its weights", so users can
"speak to their soul". Per user, that would require:

1. **Training data per user**: several hundred to a few thousand dialogues in which the soul speaks
   from that person's profile **[E]**, generated by a large model from the profile. At Sonnet-class
   prices, 1,000 dialogues of 1,500 tokens is ≈ $15-20 per user per regeneration **[E]**.
2. **A training run per user**: a LoRA on a 3-8B base, ≈ $0.50-5 of GPU time per run **[E]**, plus
   an evaluation pass.
3. **Retraining whenever the profile changes**, which in the daily loop is every few days (each
   completed lesson changes values; `progression.md` §3.2).
4. **Serving**: either multi-adapter serving on the project's GPU (one base model, an adapter per
   request) or a 10-200 MB adapter download per device **[E]**, and then all the limits of §1.3.
5. **Erasure**: deleting the adapter on account deletion (simple), and accepting that facts in weights
   cannot be cited, corrected in place, or kept from drifting.

**The cheaper equivalent.** The effect the owner describes, talking to something that *is* your profile,
comes from the context, not the weights: a per-user profile digest (block 3 in §1.5) written in the
soul's first person, cached as a per-user prefix and refreshed when the profile changes. Cost: one
cache write of ≈ 3,000 tokens per profile change (Sonnet-class ≈ $0.0075) and cache reads per turn.
A "speak to your soul" mode is then a second character sheet over the same context builder: the
Homunculus as guide, the soul as the voice of the user's own readings, both citing the same sources.
It updates the day a lesson completes, which per-user training cannot.

### 1.11 Recommendation

**Build the Homunculus as a server-side character service that calls a hosted LLM**, in this shape:

- `modules/homunculus/` (new, proposed): the context builder (§1.5), the character and stance files
  (§2.1), a provider adapter interface with one implementation, the grounding check (§2.2) and the
  evaluation harness (§2.4).
- Server routes: `POST /api/me/homunculus/messages` (streamed reply), `GET
  /api/me/homunculus/conversations`, `DELETE` of a conversation and of memory items, all behind the
  entitlement check (§3).
- Model class per route chosen on the evaluation set: one class for the helpdesk and short turns, one
  for the paid deep conversation, batch runs for the horoscope and the Hod analyser. Which class wins
  each route is the owner's decision on the evaluation numbers (§8, D2).
- No on-device model in the first version. Keep the provider adapter narrow enough that an on-device or
  self-hosted model can be added for one route later.

**Conditions under which it would flip.**

| If this becomes true | Then |
|---|---|
| On-device models with ≥ 16k-token context and acceptable quality on the §2.4 evaluation set reach the large majority of the app's active devices | move the helpdesk and short turns on-device, keep deep turns hosted (hybrid E) |
| The owner decides personal data must not reach any third-party processor, or a market's law makes the processor arrangement impractical | self-host an open-weight model (C), at ≈ $500-600 per GPU per month and with operations staff time |
| Hosted cost per paying user, at the measured usage distribution, exceeds the share of net revenue the owner sets (§1.8) and a smaller hosted model fails the evaluation | evaluate a self-hosted tuned 8B model on the same set |
| An offline mode becomes a product requirement | on-device helpdesk only; conversation still needs the server's context |
| The provider's usage policy or refusal behaviour blocks the character's stance on the evaluation set (§2.5) | try a second provider through the same adapter before considering self-hosting |

---

## 2. The character's behaviour as an engineering requirement

The owner wants the Homunculus to "push the user's buttons based on their replies to stimulate growth",
with "positive reinforcement and grounded advice" (`docs/VISION.md`). To make that steerable and
testable, the system needs the following.

### 2.1 Where the stance lives

| Layer | Holds | Format | Who changes it |
|---|---|---|---|
| Character sheet | voice, diction, the flask, FMAB register, what he knows about the app (helpdesk), how he addresses the user | Markdown, versioned (`modules/homunculus/character/homunculus.md`, proposed) | the owner |
| Stance table | the conversational **moves** and when each applies: *reflect* (say back what the reply reveals), *press* (name a pattern and ask about it), *reinforce* (name progress: a stage passed, a lesson finished, a streak), *ground* (tie advice to a reading, a period, a sky event, a journal entry), *redirect* (to a lesson, an insight, a screen). Each move has triggers drawn from data: insight groups (`now`, `pattern`, `relationship`, `timing`, `next step`, `docs/ARCHITECTURE.md`), consistency divergences, journal themes from the Hod analyser, sky events, the user's last exchanges | JSON, versioned, validated by a schema in CI like the insights rules (`insights check`) | the owner |
| Example exchanges | 10-30 owner-approved exchanges per move | JSONL | the owner |
| Model settings | model id per route, effort, output length, temperature-free (current models reject sampling parameters, **[S]**) | config | the owner, on evaluation results |
| Tuned weights | none in the recommended design | — | — |

Every reply records the character, stance and model versions it was produced under
(`conversation.character_version`, `model`), so a change can be traced to its effect.

### 2.2 Grounding: the character says only what the data says

- **Facts come from tools, not memory.** The model receives the digest (§1.5) and can call read-only
  tools: `insight(id)`, `writeup_section(module)`, `sky(date)`, `journal_search(query)`,
  `period(date)`. Each tool returns text with a source id. Tools only read through the gather and the
  screen-safe outputs.
- **Replies carry their sources.** The reply is returned as structured output: the text and a
  `sources` list of ids (insight ids, sky dates, journal entry ids). Structured outputs are supported on
  current hosted models **[S]**.
- **A grounding check runs before the reply is stored.** Deterministic checks: every cited id exists
  for this user; no number from a score field appears in the text (enforces the recorded owner
  decision on scores); dates and dasha lords named match the computed ones. A reply that fails is
  regenerated once, then sent without the failing sentence.
- **Doctrine is not invented.** The progression report found that sourced daily omen text and gochara
  interpretation do not exist in the repository (`progression.md` §4.1, §4.2, decisions D5 and D6). The
  character may describe the computed sky and the existing authored insights; it does not compose new
  astrological doctrine. This is what makes the advice "grounded" in the owner's sense.

### 2.3 How "pressing" is made specific

"Pressing on what the replies reveal" becomes a pipeline step, not a hope:

1. After each user message, a cheap classification call (or the same call's structured output) tags
   the message: themes, affect, whether it touches an existing insight, a divergence, a journal thread.
2. The stance table selects the move. Example: the user's reply contradicts a recorded divergence
   explanation → *press* with the divergence's own two questions; the user reports a completed
   practice → *reinforce* with the stage passed; the user asks "what should I do" → *ground* with the
   current period's insight and next-step rule.
3. The move and its trigger are recorded with the message, so the evaluation can check the right move
   was chosen.

### 2.4 Evaluation before release

- **The evaluation set.** 150-300 scripted scenarios **[E]**, each a synthetic profile (from
  `modules/visualizer/samples/` and the intake benchmark's synthetic narratives), a conversation so far,
  and a user message, with the expected move and the facts the reply may use. The intake module's own
  preface sets the method: "auditing fictitious narratives against benchmark".
- **Graders.** Deterministic checks (§2.2) for grounding and scores; an LLM judge with a rubric for
  voice, move choice, specificity and warmth, calibrated against 50-100 exchanges the owner rates by hand.
- **Gate.** The set runs on every change to the character, stance, context builder or model. CI runs it
  on recorded responses (as the architecture council specified for the Hod analyser, resolution §5.3);
  a live run before each release costs a few dollars **[E]**.
- **Comparison.** The same set decides the model class per route (§1.11) and any later move to a local
  model (§1.11, flip conditions).

### 2.5 Requirements imposed from outside

These are facts of the environment, not product rules. Each is stated with its source and what it
constrains. None is written into the product here; the owner decides how to meet them (§8, D5).

| Source | Requirement **[K]** unless marked | What it constrains |
|---|---|---|
| Model provider: response behaviour **[S]** | Current hosted models run safety classifiers that can decline a request (`stop_reason: "refusal"`, with categories); the operator's prompt steers but does not fully control the model's handling of some topics | The server must handle refusals; the stance's *press* move must be tested against them; a model may add its own wording on sensitive topics regardless of the character sheet |
| Model provider: usage policy (Anthropic Usage Policy and commercial terms; other providers have equivalents) | Rules for consumer-facing chatbots, including telling users they are talking to an AI, and additional requirements where minors may use the product | The character's framing and onboarding; age handling |
| Companion-chatbot laws, US states (e.g. California SB 243, in force 2026-01-01; New York's companion-model law, in force 2025-11) | Operators of companion chatbots must disclose that the bot is AI, and must maintain a protocol for users who express suicidal ideation, including referral to crisis services; California adds measures for minors and annual reporting | **Conflicts with the recorded owner decision** that self-harm is handled in the analysis only, with no support card or hotline text (`TODO.md` §2). That decision concerns the exam items; whether the Homunculus counts as a companion chatbot under these laws, and which markets are served, is for the owner and counsel |
| EU AI Act, Art. 50 (transparency obligations, applying from 2026-08) | People must be told they are interacting with an AI system | Onboarding and character framing for EU users |
| GDPR, Art. 9 | Data on health, sex life and sexual orientation is special-category; processing needs explicit consent (or another Art. 9 condition) | Consent capture before the exams that collect it; consent must cover sending it to an LLM processor |
| GDPR, Art. 28, 35, 44-49 | A data-processing agreement with each processor; a data-protection impact assessment for large-scale special-category processing; a transfer mechanism for processors outside the EU | The hosted-LLM choice and the provider contract |
| GDPR, Art. 15-17, 20 | Access, erasure and portability, including conversation logs and memory | Conversation tables in export and deletion (§1.6) |
| Washington My Health My Data Act and similar US state laws | Consumer health data (which includes mental-health data) needs separate consent and has a private right of action | Consent flow for US users |
| Apple App Store Review Guidelines 5.1.2(i) (2025 revision) | Apps must disclose where personal data is shared with third parties, including third-party AI, and get explicit permission | In-app disclosure before the first Homunculus turn in the iOS app |
| Apple 4.3(b) | The App Store calls fortune-telling a saturated category; apps there must be distinctly different | App review risk for the iOS listing; the renderer and the instruments are the distinguishing case |
| Apple 1.4.1, 5.1.3 | Health-related claims and health data are scrutinised | How the RAADS-R and borderline instruments are described in the listing |
| Apple 5.1.1(v) | Apps with account creation must offer account deletion in the app | Already needed; covers conversations |
| Google Play policies on AI-generated content and health apps | Comparable disclosure and reporting requirements | The Android listing |

---

## 3. Paid tiers and entitlements

The loop council (`docs/audit/loop-council/`, in progress) designs what is paid. This section is what
the system needs whatever the tiers turn out to be.

### 3.1 Entitlement model

| Table | Columns |
|---|---|
| `product` | `id` (internal, e.g. `tier.deep`), `features` (JSON: `insights.depth`, `writeup.sections`, `homunculus.turns_per_month`, `hands.extra_per_day` …), `store_ids` (Stripe price ids, App Store product ids, Play product ids) |
| `entitlement` | `account_id`, `product_id`, `source` (`stripe`, `apple`, `google`, `promo`, `owner`), `status` (`active`, `grace`, `billing_retry`, `expired`, `revoked`, `refunded`), `period_start`, `period_end`, `grace_until`, `original_transaction_id`, `latest_event_at` |
| `store_event` | every webhook or notification as received: `source`, `event_id` (unique, for idempotency), `payload`, `verified`, `processed_at` |

The account holds the entitlement, not the device or the store: a user who pays on the web is entitled
in the app and vice versa (subject to the store rules in §3.3). One function, `entitlements(account)`,
computes the active feature set from all rows.

### 3.2 Where gating is enforced

- **On the server, always.** Each paid route checks the feature (`require("homunculus")`), and
  depth-gated outputs filter what they return: insights by group or rule tier, write-up by section. The
  insights engine already reports `unlock` counts per exam (`server/examrunner/outputs.py:26-38`); the
  same mechanism can report what a tier would unlock, with no scores.
- **In the client, only for display.** The client reads `GET /api/me/entitlements` to show what is
  locked. A modified client gains nothing.
- **Offline.** The PWA or app caches the entitlement with its `period_end`; the server is the authority
  on the next request.

### 3.3 Purchase paths and the store rules that decide which may be used where

| Path | Where it can be used | Store fee **[K]** | Notes **[K]** |
|---|---|---|---|
| Web checkout (Stripe-class processor) | the website and the installed PWA, everywhere | none; processor ≈ 3 % + a fixed fee | No store rules apply to a PWA, because it is not in a store |
| Apple in-app purchase (StoreKit 2) | required for digital content and features unlocked inside an App Store iOS app (guideline 3.1.1) | 30 %, 15 % for small developers and after a subscriber's first year | In the US storefront, since a 2025 court order, apps may also link to web purchase without Apple's commission; the state of that order on appeal must be checked at launch. In the EU, the Digital Markets Act allows alternative payment and link-out terms with their own fees. Content bought elsewhere may be unlocked in the app if it is also offered as IAP (3.1.3(b), multiplatform services) |
| Google Play Billing | required for digital goods in Play-distributed apps outside the exceptions | 15 % on subscriptions | After the Epic v. Google judgment, US developers may offer alternative billing and links; the fee terms must be checked at launch. User-choice billing is available in several other regions |

Payment processors also screen merchants: some list psychic or fortune-telling services as restricted
or high-risk categories **[K]**. The merchant application should describe the product accurately
(psychometric profile, astronomy-based readings, visualisation) and be made before launch (§7).

### 3.4 Receipts, webhooks, restore and grace periods

| Store | Purchase verified by | Ongoing state from | Restore | Grace and retry **[K]** |
|---|---|---|---|---|
| Stripe | Checkout session completion on the server | webhooks (`checkout.session.completed`, `customer.subscription.updated` / `.deleted`, `invoice.payment_failed`), signature-verified | sign in on any device | Smart retries over days; the server sets `grace` on `past_due` |
| Apple | StoreKit 2 signed transaction (JWS) sent by the app, verified on the server against Apple's certificate chain | App Store Server Notifications V2 (signed), plus the App Store Server API to reconcile | `Transaction.currentEntitlements` in the app, posted to the server | Billing grace period configurable (3, 16 or 28 days), then billing retry up to 60 days |
| Google | purchase token sent by the app, checked with the Play Developer API (`purchases.subscriptionsv2`) | Real-time developer notifications via Pub/Sub | query purchases in the app, posted to the server | Grace period, then account hold; purchases must be acknowledged within 3 days or they are refunded |

Requirements common to all three: idempotent processing keyed on the event id (`store_event`), a
nightly reconciliation job against each store's API, refund and revocation handling, and a test mode per
store. A subscription-aggregator service can carry the three store integrations behind one webhook; it
is a vendor decision, not an architectural one, and the entitlement table stays the source of truth.

### 3.5 Metering conversation use

- Meter in **turns** for the user (understandable) and in **cost** for the project (the
  `usage_ledger`, from the token counts each response reports **[S]**).
- Quota per period per product (`homunculus.turns_per_month`), checked before the call; a turn that
  fails or is refused by the model is not counted.
- Cap the output length and context size per route, so one turn's cost is bounded (§1.8 basis).
- An owner dashboard view over `usage_ledger`, as `0002_query.sql` does for exams, so tier prices can be
  set against measured cost per user.

---

## 4. The daily loop's technical needs

The owner's loop: log in → daily horoscope (sky crossed with the personality data) → a hand of 7
question cards, up to 2 extra hands a day → the soul render gaining clarity → tap the soul (it rises,
arms out, an alchemical circle, the Tree of Life spheres come forward, each sefirah opens what has been
revealed there) → clickable anima / animus → the Homunculus. The chakra mirror is a later item
(`TODO.md` §7).

### 4.1 Status per element

| Element | Exists | Missing | Server | Resolver | Renderer / UI |
|---|---|---|---|---|---|
| **Daily horoscope** (sky × personality, "synchronicities") | The Babylonian engine reads any date; the Jyotish engine has the period tree and Saturn transits; 11 timing insight rules hold per date (`progression.md` §1.6, §4.2) | `babylonian/daily.py`, `jyotish/daily.py`, `sky.py` with caches (specified in `progression.md` §6). **Not specified anywhere**: the cross-reference with personality data. No sourced daily-omen text and no gochara text exist (`progression.md` D5, D6) | (1) Facts: the two day cards. (2) Synchronicity rules: new insight rules that fire on *sky fact × profile fact* (e.g. the running period lord is the lord the profile's pattern rules name; the Moon today in the natal Moon's sign; a period boundary within the week of a recorded divergence), written as data in `modules/insights/rules/`, sourced or marked proposed like the 175 existing rules. (3) Prose: the Homunculus voice composes the horoscope from (1) and (2) only, citing them (§2.2); generated nightly in a batch, cached per user and date in `daily_card` | `as_of` = the user's local date (needs `account.tz`, `progression.md` §6) | A horoscope card on Today |
| **Hands of 7 cards, up to 2 extra a day** | Lessons, the course session, `daily_plan`, idempotent answers, outbox (specified in `progression.md` §3, `exam-flow.md` §3.3; phase 1-2 in progress, `task.md`) | **A conflict to resolve**: `progression.md` §2 cuts lessons at subscale ends (4-10 items) so each lesson can yield a value; a fixed hand of 7 does not align with those cuts. Either a hand draws 7 items from the open lessons in order (values arrive when a lesson completes, possibly in a later hand), or lessons are re-cut to 7. **A second conflict**: swiping left or right gives two values, but most items are 4- to 9-point scales; only the PASQ forced-choice items (`pasq`, `pasqb`, 142 shown items) are binary | `daily_plan` holds hands (`hand_no` 1-3) instead of lessons; `extra hands` counted per local date, limit as a product setting or an entitlement (§3.1) | none | Card component: swipe for binary items, a chip scale on the card face for Likert items (`ux-audit.md` §3.2 controls), swipe as "confirm" or not at all (`exam-flow.md` D3 recommended no swipe navigation) |
| **Clarity building in the render** | Fidelity per module and the six emergence stages (`maps/clarity.json`, `fidelity.py`); `--previous` gives `clarity.delta` | The `provisional` store role so partial instruments raise clarity lesson by lesson (`progression.md` D3); a daily still (`ux-audit.md` O8) | `scene` with `as_of` and previous snapshot id | exists | A "took shape since yesterday" transition: render yesterday's and today's scene and blend |
| **Tap the soul: rise, arms out, alchemical circle** | `regionAt()` picks `form`, `metal`, `familiar`, `armillary`, `moon`, `base`, `sky` (`renderer.js:1407-1420`); the figure is a procedural blocky humanoid built from limbs (`geometry.js:267`, `:348`); ghost poses exist (`renderer.js:1988`); glyph drawing from turtle strings exists for the armillary | A **pose layer**: the figure is rebuilt from limb endpoints, so a pose is a set of target joint positions interpolated over time (rest → raised → arms out), not a skeletal rig. A **circle layer**: a ground-plane ring with glyphs, reusing the armillary glyph path. An **interaction state machine** in the renderer (idle → ascending → open → returning) with reduced-motion handling (`ux-audit.md` §3.8) | none | `style.circle` (palette, glyph set from the symbol lexicon, `modules/symbols/`) as map data | `renderer.setMode("tree")`, poses, circle mesh; all inside the PS1 / Valheim style (vertex snapping, affine textures, `docs/visualizer/style.md`) |
| **Tree of Life spheres; each sefirah opens what has been revealed** | `tree.json` maps every namespace to its station (`ruling.namespace_stations`: jyotish and babylonian at Chokhmah, pas at Binah, qcae at Chesed, raadsr at Gevurah, borderline at Tiferet, soir at Netzach, intake and journal at Hod, anima_animus at Yesod, consistency and clarity at Da'at, outputs at Malkhut). Fired insights already carry the route of every input key (`modules/insights/engine.py:984-1007`). The static prototype draws the tree as SVG with clarity rings (`ui/prototype/js/app.js:901-922`) | An endpoint grouping what is revealed by station; renderer spheres and their picking | `GET /api/me/tree`: per station, its modules, its clarity stage in words, the insights whose inputs route through it (from `routes`, stripped of scores like `insights_screen`), the write-up sections, and what would unlock more (the `unlock` counts). Gated by entitlement for depth (§3.2) | Sphere positions in scene space (the tree's layout, from `tree.json`) as `scene.tree` | Ten (eleven with Da'at) spheres as billboards or low-poly orbs around the raised figure; `regionAt` returns `sefirah:<id>`; tapping opens a sheet with the station's content (`ux-audit.md` §3.8 sheet) |
| **Clickable anima / animus** | `anima_animus.*` at Yesod; the figure's primary form can be `anima_figure` (`maps/forms.json`); stage spreads per figure in the scene (`form.polarity`) | A pickable region for the figure as anima or animus (today the body is `form`); the content view | Content from the Yesod station of `GET /api/me/tree` plus the Anima / Animus write-up section | Name the operative figure in the scene (already in the gather) | `regionAt` returns `anima` / `animus` for the figure, or a companion figure if the forms map places one |
| **The Homunculus in the corner** | — | Everything in §1 | §1.11 routes | none | A flask figure in the bottom-right; low-poly, same renderer or a sprite; a bottom sheet for the conversation; streaming text |
| **Chakra mirror (later)** | — | A mapping of namespaces to seven chakras (a ruling, like the tree councils) | `GET /api/me/chakras` on the same pattern as `/tree` | `scene.chakras` | The same interaction with seven points on the figure's axis |

### 4.2 What this asks of each layer

- **Server**: `today`, the sky cards and caches, the horoscope composer and its nightly batch, hands in
  `daily_plan`, `GET /api/me/tree`, the Homunculus routes, entitlements. All of it follows the
  progression report's rule: every screen is one API call, all state on the server.
- **Resolver**: `scene.tree` and `style.circle` as new map outputs; no change to the read rule.
- **Renderer**: a mode and interaction state machine, a pose layer, a circle mesh, sphere billboards,
  new `regionAt` targets, pause when hidden and context-loss recovery (`ux-audit.md` §2.5, already
  planned in phase 2b, `task.md`).

---

## 5. Journaling

### 5.1 In-app journal

A journal entry is the intake module's `entry` record (`docs/modules/intake.md` §9.1): writer, journal,
text with paragraphs, time, title. The in-app editor writes the same record through a new route
`POST /api/me/journal` (text, optional title, local time, optional link to the day's card or a
conversation). It goes through the device outbox like an answer (`exam-flow.md` §3.3), so an entry
written offline is not lost.

### 5.2 Import paths that really exist **[K]**

| Platform / app | What the platform allows | Path into the app |
|---|---|---|
| Apple Notes (iOS) | No public API to read notes. Per note: the share sheet sends text (and attachments) to an app's **share extension**; this needs a native or wrapped app, because iOS does not support the Web Share Target API for PWAs. Recent iOS versions add export of a note to Markdown and PDF. **Apple Shortcuts** can find notes (by folder, date) and read their text, then POST them to a URL | (1) Share extension in the wrapped app (§6). (2) A published Shortcut that sends a folder's notes to `POST /api/me/journal/import` with a per-user import token; works today, with no app. (3) Files: Markdown exports picked with a file input |
| Apple Notes (macOS) | Export to PDF; Markdown in recent versions; AppleScript can read all notes | Files; a Shortcut or script for bulk |
| Google Keep | Share sheet sends text; Google Takeout exports every note as JSON (with `title`, `textContent`, timestamps in microseconds) and HTML | Android share target (PWA via Web Share Target, or the wrapper); Takeout ZIP upload |
| Samsung Notes | Share as text or PDF; export | Share target; files |
| Obsidian, Logseq, Bear, iA Writer | Markdown files (Bear also exports Markdown) | Files: the `journal` adapter already reads Markdown with front matter and dated logs |
| Day One | JSON export | already supported (`dayone` adapter) |
| Notion | Markdown or HTML export | Files: `journal` and `html` adapters |
| Evernote | ENEX (XML) export | needs a new adapter |
| Plain text, WordPress, RSS, Atom, JSON | — | already supported (7 entry adapters, `docs/ARCHITECTURE.md` "How intake works") |

### 5.3 How imported entries reach the analysis and the Homunculus

1. **Upload route** (none exists today; `TODO.md` §5: "the server has no upload for them"):
   `POST /api/me/journal/import` accepting files (Markdown, text, HTML, JSON, ZIP for Takeout) or a JSON
   body from a Shortcut or share extension.
2. **Per-user intake store.** The intake module keeps one store directory per use (`index.sqlite` plus
   logs, `docs/modules/intake.md` §2). The server needs one store per subject under `MC_DATA_DIR`, or the
   intake index moved into the main database behind the existing storage adapter. The second is better
   for backup, deletion and a later move to managed Postgres.
3. **Ingest** with the existing adapters, the writer fixed to the account (`--author`), the zone from
   `account.tz`. Two new adapters are needed: Google Keep Takeout JSON (`textContent` is not among the
   keys `journal-json` guesses) and Evernote ENEX.
4. **`journal.*` keys** from `stats --journal` appended to the profile (exists as CLI; needs a server
   call).
5. **The Hod analyser** (specified, not built: architecture council §5) reads the entries for
   `journal.lang.*`, `journal.affect.*`, `journal.evidence.*`, `journal.content.themes`. Run it in
   batches (half price **[S]**) when new entries arrive, at most daily. Its output feeds Da'at's measure
   and the insights; the Homunculus reads it through the gather like everything else.
6. **Retrieval index** (§1.6) over entry text, so the Homunculus can quote the user's own words with the
   entry's date.

### 5.4 Storage

Entries are the most private text in the system. They live in the runner's database (or the intake
tables moved into it), are included in the export, deleted with the account, and are sent to a model
provider only as retrieved passages for a turn or as analyser input (§1.9). The import token for
Shortcuts is a separate, revocable, scope-limited token (journal import only).

---

## 6. Backend, web and mobile ports

The owner will decide these later (`docs/VISION.md`, header). This section lays the options out so the
decision is quick when it comes.

### 6.1 Backend options

| | B1. Current Python server, self-hosted container + managed PostgreSQL | B2. Supabase for auth, database, storage, row-level security; Python as a separate service | B3. Python on a serverless platform |
|---|---|---|---|
| Auth | own OIDC for Google and Apple, already built and tested (`oidc.py`, 72 server tests, `TODO.md` §1) | Supabase Auth (Google, Apple, email); the Python service verifies Supabase's JWTs | as B1 |
| Database | SQLite now; PostgreSQL already supported by both stores (`docs/modules/server.md` §12, tested with `UPROFILE_TEST_PG`) | Supabase Postgres; the existing migrations run there; row-level security policies per table keyed on `auth.uid()` | managed Postgres |
| Storage (journal imports, stills) | a volume or an object store behind an adapter | Supabase Storage with policies | object store |
| Where the Python scorers and the C++ ephemeris drivers run | in the same container (as `server/Dockerfile` does, Astrolog compiled in) | **not in Supabase Edge Functions**: those run TypeScript/JavaScript on Deno, with no Python and no native binaries **[K]**. They run in a container service beside Supabase, calling the database with a service key | Python serverless functions can run the pure-Python scorers; the Swiss Ephemeris drivers and Astrolog are native binaries that must be built for the platform's runtime, and bundle-size, cold-start and duration limits apply **[K]**. GeoNames (≈ 165,000 places) needs a database, not a bundled file |
| What edge functions can do | — | Stripe and store webhooks, the LLM call and its stream (the provider SDKs have TypeScript versions **[S]**), push sending, auth hooks | the same |
| Streaming the Homunculus | Starlette / uvicorn step (§1.6) | an edge function streams | supported by most platforms, with duration limits **[K]** |
| Two languages to maintain | no | yes (Python and TypeScript) | no |
| Migration effort | small: set `MC_DB` / `MC_PROFILE_DB`, move data with `export-bundle` / `import-bundle` (`server.md` §11) | medium: auth replacement, RLS policies, a second service | medium to large: ephemeris builds |

### 6.2 Web view

The UI is static files (`ui/prototype/`) plus the renderer modules. It can be served by the Python
server (today, same origin) or by any static host or CDN, including Vercel-class platforms, with the
API on another origin (`MC_CORS_ORIGINS` exists, `server.md` §2). Static hosting is cheap and fast and
changes nothing in the architecture; it does mean a second origin for cookies, CORS and the service
worker's scope, so the API should move to a subdomain at the same time.

### 6.3 Phones

| | P1. Installed web app (PWA) | P2. Web view wrapper (Capacitor-style) | P3. Native shells (Swift / Kotlin) |
|---|---|---|---|
| WebGL renderer | runs as in the browser; iOS loses WebGL contexts in the background, handled by context-loss recovery (`ux-audit.md` §6) | runs in WKWebView / Android WebView, same code **[K]** | must be ported to Metal / Vulkan / a native engine, or embedded in a web view anyway |
| In-app purchase | not available and not required: web checkout, no store fee (§3.3) | required for store-distributed digital features; via a plugin; plus web checkout where the store rules allow links | required; StoreKit and Play Billing directly |
| Push | Web Push: Android yes; iOS only for an installed home-screen app, iOS 16.4+ (`ux-audit.md` §6) | APNs and FCM through plugins | APNs and FCM |
| Notes import | file upload; Android Web Share Target; iOS Shortcut (§5.2) | adds a native share extension on iOS and a share target on Android | as P2 |
| On-device model | WebGPU only (§1.3 B) | native runtime or the platform model through a plugin (§1.3 A) | native runtime or the platform model |
| Store presence and discovery | none | App Store and Play | App Store and Play |
| App review risk | none | Apple 4.2 (minimum functionality) is a risk for thin wrappers; this app's renderer and offline outbox are substantial **[K]**; 4.3(b) for the category (§2.5) | 4.3(b) |
| Effort | small (manifest, service worker, icons: `ux-audit.md` §7.2) | medium | large, two codebases |

### 6.4 Comparison and order of decisions

| Decision | Options | Recommended | When to decide |
|---|---|---|---|
| 1. Where the stores live at launch | SQLite on a volume; managed Postgres; Supabase Postgres | managed Postgres (any provider; Supabase's is one) | before the first paying user |
| 2. Auth | keep own OIDC; move to Supabase Auth | keep own OIDC unless decision 1 picks Supabase *and* email sign-in is wanted | with decision 1 |
| 3. Web hosting | Python server same-origin; static host + API subdomain | same-origin until traffic or caching needs a CDN | when the PWA ships |
| 4. Phones, first step | PWA; wrapper; native | PWA (no store fees, no review, the renderer as is) | now (already in `ux-audit.md` §7.2) |
| 5. Phones, store step | wrapper; native | wrapper, when store presence, iOS push for non-installers, or the Notes share extension is needed | after PWA retention data |
| 6. Payments | web checkout; IAP | web checkout first; IAP with the wrapper | with decisions 4 and 5 |
| 7. Homunculus model per route | §1.7 classes | by the evaluation set (§2.4) | before the paid tier launches |

### 6.5 What to build now so that no door closes

- **API-first.** Every screen is one JSON call (already the progression report's rule). No server-rendered
  pages. The same API serves the PWA, a wrapper and a native shell.
- **Auth abstraction.** One `authenticate(request) -> account` function that accepts the server's own
  bearer tokens today and could accept a Supabase or store-linked JWT tomorrow. The `identity` table
  already allows several providers per account (`progression.md` D11); keep it that way.
- **Storage abstraction.** Both stores already open through one adapter for SQLite and PostgreSQL
  (`server.md` §12). Put journal imports, stills and conversation data behind the same adapter, and file
  blobs behind a two-method blob interface (`put`, `get`) with a volume implementation.
- **Entitlements independent of the store** (§3.1), so web and store purchases converge on one account.
- **Provider-neutral LLM adapter** (§1.11), so a provider change or an on-device route is an adapter.
- **Push channel column** (`push_subscription.channel`: `webpush`, `apns`, `fcm`; `progression.md` §6).
- **Engines as a service boundary.** Keep the scorers and ephemeris drivers callable as functions of the
  Python service, never from the client, so a backend change never moves them.

---

## 7. Risks and unknowns, ranked

| # | Risk or unknown | Why it matters | How to retire it cheaply |
|---|---|---|---|
| 1 | **Swiss Ephemeris licence.** The vendored sources are dual-licensed AGPL or the Swiss Ephemeris Professional Licence (`modules/astrofait/swephexp.h:23-37`, `MODULE.md`); Astrolog is GPL v2 (`modules/astrofait/license.htm`) | A paid network service using AGPL code must offer its complete corresponding source to its users, unless the professional licence is bought **[K]**; GPL v2 obligations apply when binaries are distributed (an app bundle would be) | Read both licences against the planned deployment (server-only vs bundled); price the professional licence from Astrodienst; owner decision before charging (§8, D6) |
| 2 | **Self-harm ruling versus companion-chatbot law and provider behaviour** (§2.5) | Could block launch in some US states and app stores, or make the character behave differently from the stance | Counsel's reading of whether the Homunculus is a "companion chatbot" under the laws named; a 30-scenario test of the chosen model on self-harm-adjacent turns |
| 3 | Hosted model refuses or softens the *press* move | The core of the character | Run 50 *press* scenarios from the evaluation set on two model classes; count refusals and judge tone (≈ $5) |
| 4 | Cost per heavy user exceeds the tier's net revenue (§1.8) | Margins | Instrument token use from the first prototype (`usage_ledger`); a week of owner and tester use gives the real turn size and session length to replace the [E] basis |
| 5 | Grounding failures: the character asserts facts not in the data | Trust; the owner's "grounded advice" | The deterministic checks of §2.2 on 200 generated replies; target zero uncited dates or lords |
| 6 | App Store rejection under 4.3(b) (fortune-telling saturation) or health scrutiny | The store route | Submit the wrapped app to TestFlight external review early with a clear description; or ship PWA first and defer |
| 7 | Payment processor classifies the merchant as high-risk | Web checkout | Apply for the merchant account with the product description before building checkout |
| 8 | GDPR special-category consent and the processor chain | EU users | A one-page data map (what goes where, §1.9) and a DPIA draft; the provider's DPA and transfer terms checked |
| 9 | Hand-of-7 versus subscale-aligned lessons; swipe versus multi-point scales (§4.1) | Measurement validity of the instruments | Owner ruling; prototype both card variants with 5 users |
| 10 | WebGL tap-the-soul sequence on low-end phones | The signature interaction | Build the pose and circle layers on the sample scenes; measure frame time on a mid-range Android with the existing headless check plus a real device |
| 11 | Context builder size creep | Cost and latency | Token-count each block in CI on the sample profiles (`count_tokens` endpoint **[S]**); a budget per block |
| 12 | On-device model viability (if the owner wants local) | Flip conditions in §1.11 | A one-day spike: run a 3B model with WebLLM on an iPhone (Safari 26) and a mid-range Android with the real 10k-token context; record download, memory, first-token time, tokens per second and battery drop over 10 turns |
| 13 | Notes import adoption on iOS without a native share extension | Journal context | Publish the Shortcut to testers; measure how many import at all |

---

## 8. Decisions for the owner

Recommendation first in each.

1. **D1. The Homunculus's architecture.** *Recommend a server-side character service calling a hosted
   LLM through a provider-neutral adapter, with the stance as versioned data and context from the
   gather, insights, the sky, journal retrieval and memory (§1.11).* Alternatives: a tuned SLM on device
   or self-hosted (§1.3-1.4), or a hybrid. The recommendation flips under the conditions in §1.11.

2. **D2. Model class per route.** *Recommend deciding on the evaluation set (§2.4): run the same
   scenarios on a small, a mid and a large hosted class, and pick per route (helpdesk, deep
   conversation, nightly horoscope, Hod analyser).* At regular use the spread is about $0.09 to $3.57 per
   user per month (§1.8). The architecture council already proposed the large class for the Hod analyser
   and left a cheaper trial to the owner (resolution §6, item 7).

3. **D3. Per-user weights ("speak to your soul").** *Recommend not training per-user weights; build a
   "soul voice" mode as a second character over the same per-user cached context (§1.10).* Per-user
   training costs more, updates more slowly than the daily loop, and cannot cite its facts.

4. **D4. Where the stance lives and how it is changed.** *Recommend a character sheet and a stance table
   in the repository, changed by the owner, gated by the evaluation set in CI, with every reply recording
   the versions it was made under (§2.1, §2.4).*

5. **D5. Self-harm and companion-chatbot requirements.** *Recommend taking counsel's reading of whether
   the Homunculus falls under the US companion-chatbot laws and the EU AI Act's transparency article,
   then choosing the markets and the response.* The recorded ruling (`TODO.md` §2) covers the exams;
   the laws in §2.5 may impose a crisis-referral protocol on a companion chatbot, and hosted models may
   add their own wording on these topics. This report adds no rule; the choice is the owner's.

6. **D6. The Swiss Ephemeris licence.** *Recommend settling it before the first paid tier: either buy
   the Swiss Ephemeris Professional Licence, or accept AGPL terms and publish the service's source.*
   Astrolog's GPL v2 matters if binaries are ever shipped inside an app bundle.

7. **D7. Phones.** *Recommend the installed PWA first (web checkout, Web Push, the renderer unchanged),
   then a Capacitor-style wrapper when store presence, iOS push for users who do not install, or the Notes
   share extension is wanted.* Native shells are not recommended: they would require porting the WebGL
   renderer.

8. **D8. Backend.** *Recommend staying on the Python server and moving both stores to managed PostgreSQL
   before the first paying user; adopt Supabase only if its auth or storage is wanted, keeping the Python
   engines in a container beside it.* The engines cannot run in edge functions (§6.1).

9. **D9. Payments and entitlements.** *Recommend a store-independent entitlement table enforced on the
   server, web checkout first, in-app purchase added with the wrapper, and conversation metered in turns
   with cost tracked per user (§3).*

10. **D10. Journal import.** *Recommend the in-app journal and file import first (Markdown, text, HTML,
    Day One, plus new Keep Takeout and ENEX adapters), an iOS Shortcut for Apple Notes, and the native
    share extension with the wrapper (§5).* Imported entries go through the existing intake adapters into
    a per-user store in the main database, and to the Hod analyser in daily batches.

11. **D11. The daily horoscope's text.** *Recommend computed facts plus synchronicity rules written as
    insight-rule data, with the Homunculus composing the prose from those alone, nightly in a batch
    (§4.1).* This keeps the open rulings on sourced doctrine (`progression.md` D5, D6) intact.

12. **D12. Hands of 7 and swipe.** *Recommend hands that draw 7 items from the open lessons in order
    (keeping subscale-aligned lessons), swipe only for binary items, and a chip scale on the card for the
    rest (§4.1).* The alternative, re-cutting lessons to 7, gives values at arbitrary points inside
    subscales.
