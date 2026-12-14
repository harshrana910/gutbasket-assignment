# AI Development Session Summaries (`ai-logs/`)

Concise, factual summaries of the development sessions completed for the Gutbasket take-home assignment.

---

## Session 1 — Workspace Inspection & Project Setup (Milestone 1)
- Inspected `c:\Users\HP\Desktop\gutbasket-assignment` (initially an empty Git repository with Python 3.12.4 installed; Node.js/npm not present).
- Agreed on architecture: Part B (Python, no FastAPI, TF-IDF optimization, independent medical safety, Hinglish support) as Priority 1; Part A (vanilla HTML/CSS/JS, `classic.json`, `hazelnut.json`, `offer.json`) as Priority 2.
- Created project directories (`kb/`, `eval/`, `results/`, `ai-logs/`, `part-b-brew-buddy/tests/`, `part-a-product-page/{config,data,scripts,styles}`) and root files (`.gitignore`, `.env.example`, `AGENTS.md`, `README.md`, `AI_NOTES.md`).

## Session 2 — KB Creation & Grounding Audit
- Created the 5 mandatory KB entries (`kb-001-storage.md` through `kb-005-caffeine.md`) and 12 initial additional entries.
- User identified inaccuracies in the initial drafted KB; corrected `kb-001`–`kb-005` to match exact assignment facts (2–6°C, 7 days, 4 weeks, 1:8 ratio, 12–16 hours, strain before serving, food not medicine / consult doctor, 1–2 day ship / 3–7 day delivery, 150mg/200ml & 60mg/instant cup).
- Removed unsupported `kb-extra-*` files (invented prices, `BREW10`, return policies, `kb-extra-007` coarse-grind rationale, etc.) and finalized 10 grounded additional entries derived strictly from `kb-001`–`kb-005` and straightforward arithmetic.
- Synced `eval/questions.txt` (15 questions) and `eval/expected.md` (15 criteria).

## Session 3 — Baseline Implementation & Evaluation
- Implemented `part-b-brew-buddy/config.py`, `baseline.py` (`load_kb`, `SYSTEM_PROMPT` with full KB, isolated `call_llm`, `answer` with `perf_counter` latency and `RuntimeError` validation on missing `usage_metadata`), and `run_baseline_eval.py`.
- Added 10 mocked unit tests in `part-b-brew-buddy/tests/test_brew_buddy.py` (all 10 passed).
- Executed `run_baseline_eval.py` against `gemini-3.5-flash-lite`, recording `results/baseline_results.json` (15/15 completed, `26,632` input tokens, `1,178` output tokens, `1.5162s` avg latency, `14/15` quality due to Q8 citing the then-present `kb-extra-007`).

## Session 4 — TF-IDF Optimization & Evaluation
- Implemented `part-b-brew-buddy/retriever.py` (pure-Python TF-IDF + Hinglish normalization), `optimized.py` (top-3 retrieval + independent medical safety rules), and `run_optimized_eval.py`.
- Audited retrieval across all 15 questions; fixed ranking pollution from generic words (`gutbasket`, `recommend`, `product`) and dominant char n-grams by expanding `_STOPWORDS`, stripping `# KB-XXX:` headers, and weighting word/bigram features above char 4-grams.
- Added 10 mocked unit tests in `part-b-brew-buddy/tests/test_optimized.py` (20/20 total tests passed).
- Executed `run_optimized_eval.py`, recording `results/optimized_results.json` (15/15 completed, `7,475` input tokens — 71.9% reduction, `1,221` output tokens, `2.9058s` avg latency, **15/15** quality PASS).

## Session 5 — Part A Implementation (Vanilla Product Page)
- Created `part-a-product-page/data/classic.json` (Daily Brew Classic Cold Brew, 200ml × 6 pack, ₹540 / MRP ₹600, Save ₹60 / 10%), `data/hazelnut.json` (same schema, explicitly marked as demo/unconfirmed data), `config/offer.json` (date-controlled demo banner), and local SVG assets.
- Built `index.html`, mobile-first `styles/main.css` (`375px` and desktop `768px+`), and modular ES6 scripts (`dataLoader.js`, `renderer.js`, `main.js`) supporting `?product=classic|hazelnut`, invalid-param fallback, `?offerDate=` testing, quantity controls, demo cart feedback, and FAQ accordion.

## Session 6 — Customer Reviews Upgrade & Documentation
- Added `part-a-product-page/scripts/reviews.js` and updated `renderer.js` and `styles/main.css` to replace the plain review placeholder with an honest empty state (*"No verified customer reviews yet"*) and a responsive `localStorage` **Demo Review Form** labelled `"Local Demo Review"`.
- Verified Part B tests (`20 passed`), JSON validity, and updated `README.md`, `AI_NOTES.md`, and `ai-logs/session-summary.md`. Note: automated live browser QA could not run in this environment because `chrome_devtools` MCP tools were unavailable; manual browser verification instructions are documented in `README.md`.
