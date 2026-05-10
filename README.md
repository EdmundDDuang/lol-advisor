# 🎮 LoL Beginner Advisor — GenAI Champion & Build Recommendation System

## 1. Context, User, and Problem

**Target User:** Beginner and casual League of Legends players who feel overwhelmed by champion and item choices.

**Workflow:** A new player is about to start a match and doesn't know which champion to pick or how to build it. Existing tools like OP.GG show raw win rates and pick rates, but offer no explanation and no personalization. The player types what they want in plain English, and the system returns beginner-friendly recommendations with explanations.

**Why this matters:** New players who don't understand champion choices often feel frustrated and quit. A system that explains *why* a champion fits their request — not just *what* the stats are — lowers the barrier to entry and makes the game more approachable.

---

## 2. Solution and Design

**What was built:** A Streamlit web application with two modes side-by-side:
- **GenAI Advisor** (left): Uses GPT-3.5-turbo to generate personalized recommendations with explanations and tips
- **Baseline** (right): Shows filtered champion stats only, similar to OP.GG

**Key GenAI design choices:**
- **Retrieval-augmented approach** (without full RAG): User preferences are used to filter a local champion JSON dataset. Only relevant candidates are passed to the LLM, reducing hallucination.
- **No agents or multiple models**: A single GPT-3.5-turbo call with a clear system prompt handles everything. This is the simplest design that works.
- **Structured champion data**: Each champion entry includes role, difficulty, playstyle, win rate, core build, starter items, runes, and tips — giving the LLM grounded facts to work with.

**System flow:**
```
User input (text + optional filters)
        ↓
Filter champion dataset by role / difficulty / playstyle
        ↓
Build context string from top 5 matching champions
        ↓
GPT-3.5-turbo → top 3 recommendations with explanations
        ↓
Display side-by-side with baseline stats
```

---

## 3. Evaluation and Results

**Baseline:** Filters the same champion dataset and displays raw stats (win rate, pick rate, core build) — no explanation, no personalization.

**Test queries used:**
1. "I want an easy mid champion with a safe playstyle."
2. "Recommend a beginner-friendly support champion."
3. "I want something simple to play in bot lane."
4. "I like tanky champions that can engage in teamfights."

**Rubric (per query):**
| Metric | Baseline | GenAI |
|---|---|---|
| Has natural language explanation | ✗ | ✓ |
| Personalized to the query | ✗ | ✓ |
| Includes actionable tips | ✗ | ✓ |
| Avg word count | ~40 | ~300 |

**Where the GenAI system works well:**
- When the query maps clearly to role/difficulty/playstyle filters
- When the user wants to understand *why* a champion is recommended

**Where it fails or struggles:**
- Very vague queries with no role or playstyle hints
- If champion data is outdated (game patches change win rates)
- Occasionally gives overly generic explanations when query is ambiguous

**Human-in-the-loop note:** A human coach or experienced player should review recommendations for newer patches. The system is a starting point, not a definitive answer.

**Data note:** Champion data (win rates, builds, runes) is based on general game knowledge and may not reflect the latest patch. In a production version, this would be replaced with live data from Riot's Data Dragon API.

---

## 4. Artifact Snapshot

The app has two panels:
- **Left**: Text input + filter dropdowns + AI recommendation button
- **Right**: Baseline stats display (always visible for comparison)

**Sample input:** `"I want an easy mid champion with a safe playstyle."`

**Baseline output (right panel):**
```
1. Annie — Win Rate: 52.7% | Pick Rate: 4.3%
   Core Build: Luden's Tempest, Shadowflame, Rabadon's Deathcap

2. Lux — Win Rate: 51.5% | Pick Rate: 9.2%
   Core Build: Luden's Tempest, Shadowflame, Rabadon's Deathcap
```
*(Raw stats only — no explanation, no personalization)*

**GenAI output (left panel):**
```
1. Annie
   Annie is one of the best beginner mid-laners because her kit is simple
   and her burst combo is easy to execute. She is a safe pick because she
   can poke from range and her stun makes her hard to all-in.
   Build: Luden's Tempest → Shadowflame → Rabadon's Deathcap
   Tip: Count your spell casts to 4, then stun and burst with W+Q+Tibbers.

2. Lux
   ...
```
*(Personalized explanation + actionable tips in plain language)*

Run the app locally for the full interactive experience (see setup below).

---

## Setup and Usage

### Requirements
- Python 3.9+
- OpenAI API key with GPT-3.5-turbo access (the grader must supply their own key — no key is included in this repository)

### Install dependencies
```bash
pip install -r requirements.txt
```

### Run the app
```bash
streamlit run app/app.py
```

The app will open in your browser at `http://localhost:8501`.

**To provide your API key:** paste it into the "OpenAI API Key" field in the left sidebar. The key is used only for the current session and is never stored.

### Run evaluation
```bash
python app/evaluation.py --api_key YOUR_OPENAI_KEY
```

Results are saved to `evaluation_results.json`.

---

## Project Structure
```
lol_advisor/
├── data/
│   └── champions.json       # Champion dataset (10 champions)
├── app/
│   ├── app.py               # Streamlit frontend
│   ├── recommender.py       # Core logic: filtering + GPT call
│   └── evaluation.py        # Evaluation script (GenAI vs baseline)
├── requirements.txt
└── README.md
```

---

## Notes
- No API keys are committed to this repository. The grader must supply their own OpenAI key via the sidebar or `--api_key` flag.
- Only public game data is used. No personal or sensitive information.
- RAG, agents, and multiple models were deliberately avoided per course guidelines — the simplest design that works well is preferred.
