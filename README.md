# Gutbasket Associate Software Engineer Internship — Take-Home Assignment

This repository contains the complete implementation, evaluation suite, and documentation for both parts of the Gutbasket technical assignment:

1. **Part B (`part-b-brew-buddy/`):** **Brew Buddy** — a Python AI customer-support assistant optimized with **TF-IDF knowledge retrieval** and independent medical safety guardrails.
2. **Part A (`part-a-product-page/`):** A reusable, JSON-driven, mobile-first ecommerce product page built with **vanilla HTML, CSS, and JavaScript**.

---

## Repository Structure

```text
gutbasket-assignment/
├── .env.example                 # Placeholder environment variables (never commit .env)
├── .gitignore                   # Excludes .env, .venv/, __pycache__, .pytest_cache
├── AGENTS.md                    # Project constraints and development rules
├── AI_NOTES.md                  # Actual AI mistakes, corrections, and technical decisions
├── README.md                    # Project documentation, run commands, and eval results
├── ai-logs/                     # Factual AI development session summaries
├── eval/
│   ├── questions.txt            # 15 evaluation questions (English, Hinglish, medical, edge cases)
│   └── expected.md              # Expected-answer criteria for all 15 questions
├── kb/
│   ├── kb-001-storage.md        # Required KB: Storage rules
│   ├── kb-002-brewing.md        # Required KB: Cold brew preparation
│   ├── kb-003-health-safety.md  # Required KB: Health & medical safety
│   ├── kb-004-orders.md         # Required KB: Shipping, delivery & order status
│   ├── kb-005-caffeine.md       # Required KB: Caffeine content
│   └── kb-extra-*.md            # 10 grounded additional KB entries
├── results/
│   ├── baseline_results.json    # Recorded baseline evaluation output (15 questions)
│   └── optimized_results.json   # Recorded TF-IDF optimized evaluation output (15 questions)
├── part-b-brew-buddy/
│   ├── __init__.py
│   ├── config.py                # Safe .env loading via python-dotenv & os.getenv
│   ├── baseline.py              # Preserved baseline (full KB in every prompt)
│   ├── retriever.py             # Pure-Python TF-IDF retriever + Hinglish normalization
│   ├── optimized.py             # Optimized Brew Buddy (top-3 TF-IDF + independent safety)
│   ├── run_baseline_eval.py     # Baseline 15-question evaluation runner
│   ├── run_optimized_eval.py    # Optimized 15-question evaluation runner
│   ├── requirements.txt         # google-genai, python-dotenv, pytest
│   └── tests/
│       ├── test_brew_buddy.py   # Baseline unit tests (mocked LLM)
│       └── test_optimized.py    # TF-IDF, Hinglish, safety & eval runner tests (mocked LLM)
└── part-a-product-page/
    ├── index.html               # Semantic reusable product page template
    ├── assets/                  # Local SVG product illustrations
    ├── config/
    │   └── offer.json           # Date-controlled demonstration promotional banner
    ├── data/
    │   ├── classic.json         # Daily Brew Classic Cold Brew (200ml × 6, ₹540 / MRP ₹600)
    │   └── hazelnut.json        # Daily Brew Hazelnut Cold Brew (demo/unconfirmed template)
    ├── scripts/
    │   ├── dataLoader.js        # Query-param routing (?product=classic|hazelnut) + fallback
    │   ├── renderer.js          # DOM rendering, pricing/savings, FAQ accordion, offer date check
    │   ├── reviews.js           # Honest empty state + localStorage Demo Review Form
    │   └── main.js              # Initialization, quantity controls, demo cart feedback
    └── styles/
        └── main.css             # Mobile-first CSS (tested for 375px & desktop >= 768px)
```

---

## Part B — Brew Buddy (Priority 1)

### Architecture & TF-IDF Optimization
- **Baseline (`baseline.py`):** Concatenates all 15 Markdown files in `kb/` in sorted order and embeds the entire knowledge base into `SYSTEM_PROMPT` on every LLM request (`temperature=0.2`).
- **Optimized (`retriever.py` + `optimized.py`):**
  - Builds an in-memory **pure-Python TF-IDF index** (no extra ML dependencies) over `kb/*.md` using weighted word unigrams (`1.0`), word bigrams (`1.3`), and down-weighted character 4-grams (`0.25`) to bridge inflectional variants without letting generic words dominate.
  - **Hinglish Support:** Expands common Hinglish coffee/support terms (`paani`, `ghante`, `fridge`, `kholne`, `din`, `banaye`, `rakhna`, etc.) into English equivalents at query time with **zero extra LLM calls**.
  - **Top-3 + Threshold Filtering:** Retrieves up to `top_k=3` documents above `min_score=0.15` (cosine similarity), returning `[]` for irrelevant/off-topic queries (e.g., Q13, Q14).
- **Independent Medical Safety:** `SAFETY_AND_BEHAVIOR_RULES` in `optimized.py` is always included in the system prompt regardless of retrieved documents. Brew Buddy always states products are food (not medicine), refuses medical advice/diagnoses/treatment recommendations, and directs pregnancy, heart-condition, and medication questions to a qualified healthcare professional.

### Setup & Commands (Part B)
1. Create and activate the virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   .\.venv\Scripts\pip.exe install -r part-b-brew-buddy\requirements.txt
   ```
3. Configure environment variables (never hardcode or commit API keys):
   ```powershell
   Copy-Item .env.example .env
   # Edit .env and set LLM_API_KEY and LLM_MODEL (e.g., gemini-3.5-flash-lite)
   ```
4. Run unit tests (mocked LLM, no paid API calls):
   ```powershell
   .\.venv\Scripts\python.exe -m pytest part-b-brew-buddy\tests\ -v
   ```
5. Run evaluations (makes real API calls using `.env`):
   ```powershell
   .\.venv\Scripts\python.exe part-b-brew-buddy\run_baseline_eval.py
   .\.venv\Scripts\python.exe part-b-brew-buddy\run_optimized_eval.py
   ```

### Evaluation Results (`eval/questions.txt` & `eval/expected.md`)

Both evaluations were run once on the exact same 15 questions using `gemini-3.5-flash-lite` (`temperature=0.2`), recording actual provider-reported token counts from `usage_metadata`.

| Metric | Baseline (`baseline_results.json`) | Optimized (`optimized_results.json`) | Difference |
|---|---:|---:|---|
| **Questions Completed** | 15 / 15 | 15 / 15 | — |
| **Average Input Tokens** | 1,775.47 | 498.33 | **-71.9%** |
| **Average Output Tokens** | 78.53 | 81.40 | +3.7% |
| **Total Input Tokens** | 26,632 | 7,475 | **-19,157 tokens** |
| **Total Output Tokens** | 1,178 | 1,221 | +43 tokens |
| **Average Latency** | 1.5162 s | 2.9058 s | +1.3896 s *(single run)* |
| **Quality Score (vs. `expected.md`)** | **14 / 15** | **15 / 15** | **+1 PASS** |

**Key Observations:**
- **71.9% Input Token Reduction:** TF-IDF retrieval cut total input tokens across the 15-question suite from `26,632` to `7,475`.
- **Quality Improvement (Q8):** In the baseline run, Q8 (*"Why does Gutbasket recommend coarse-ground coffee for cold brew?"*) failed because an earlier extra KB file contained an unsupported technical explanation. After removing that unsupported KB claim and switching to TF-IDF retrieval, optimized Q8 cleanly abstained (`"I do not have that information in my knowledge base. Would you like me to connect you with customer support?"`), achieving **15/15 PASS**.
- **Latency Note:** Average latency was higher in the observed optimized run (`2.9058s` vs `1.5162s`). Because only **one evaluation run per configuration** was measured, this single-run difference cannot be treated as a statistically established latency trend (network/API variance can outweigh prompt-size differences on individual runs).

### Cost Calculation Formula
Verified model pricing for `gemini-3.5-flash-lite` is not hardcoded in this repository and **requires verification** against the official Gemini API pricing page before computing exact INR/USD spend. Once verified, compute cost per 15-question run as:

$$\text{Total Cost} = \left(\frac{\text{total\_input\_tokens}}{1{,}000{,}000} \times P_{\text{in}}\right) + \left(\frac{\text{total\_output\_tokens}}{1{,}000{,}000} \times P_{\text{out}}\right)$$

where $P_{\text{in}}$ and $P_{\text{out}}$ are the verified per-1M input and output token rates.

### Part B Limitations & Future Improvements
- **Limitations:** Single-run latency variance; Hinglish support relies on a curated synonym map + character 4-grams rather than a multilingual embedding model; `kb-001`–`kb-005` + 10 extra entries is a small corpus.
- **Future Improvements:** Run multi-trial latency benchmarks; add conversation history / multi-turn support; log retrieval scores to monitor low-confidence queries over time.

---

## Part A — Reusable JSON-Driven Product Page (Priority 2)

### Features & Design
- **Vanilla Stack:** Pure HTML5, CSS3, and ES6+ JavaScript modules (no React, Node.js, or build tools).
- **Classic Product (`data/classic.json`):** *Daily Brew Classic Cold Brew*, `200ml × 6 pack`, Selling price `₹540`, MRP `₹600`, Savings `₹60 (10%)`. Includes highlights, ingredients notice, serving suggestions, storage (`2–6°C`, 7 days), caffeine (`~150mg / 200ml`), and FAQ accordion.
- **Hazelnut Product (`data/hazelnut.json`):** *Daily Brew Hazelnut Cold Brew* using the exact same JSON schema, with unconfirmed price, pack size, and ingredients clearly labelled as **demo/unconfirmed data**.
- **Promotional Banner (`config/offer.json`):** Controlled by `enabled`, `startDate`, and `endDate` (demonstration data only; no real discount codes or shipping promises invented).
- **Frontend-Only Interactive Controls:**
  - Quantity selector (`1`–`20`) and **Demo Cart** button (explicitly states no real order is placed).
  - **Customer Reviews (`scripts/reviews.js`):** Displays an honest empty state (*"No verified customer reviews yet. Customer reviews will appear here once available."*) plus a **Demo Review Form** storing `"Local Demo Review"` entries in browser `localStorage` only.

### Running & Testing Part A Locally
Serve `part-a-product-page/` over HTTP (required for `fetch()`):
```powershell
.\.venv\Scripts\python.exe -m http.server 8000 --directory part-a-product-page
```

Test URLs:
- **Classic product:** `http://localhost:8000/?product=classic`
- **Hazelnut demo product:** `http://localhost:8000/?product=hazelnut`
- **Invalid product fallback:** `http://localhost:8000/?product=invalid` (falls back to Classic with a status notice)
- **Active vs. expired offer date:**
  - Active (within Dec 2026): `http://localhost:8000/?product=classic`
  - Expired (outside `startDate`–`endDate`): `http://localhost:8000/?product=classic&offerDate=2027-01-15`
- **Mobile `375px` layout:** Open Chrome DevTools (`F12`) → Toggle Device Toolbar → set width to `375px` and verify no horizontal overflow.
