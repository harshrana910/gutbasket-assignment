# AI_NOTES.md — AI Collaboration Log & Technical Decisions

This file documents actual technical decisions, AI mistakes/suboptimal outputs observed during development, and how they were caught and corrected.

---

## Observed AI Mistakes & Corrections

### 1. Unsupported Knowledge-Base Claims During Initial KB Expansion
- **Context:** Initial creation of `kb-001`–`kb-005` and the 12 additional KB files (`kb-extra-*`) before the assignment PDF details were pasted into chat.
- **What Went Wrong:** The AI drafted plausible-sounding but unverified Gutbasket details (e.g., `70% Chikmagalur Arabica`, `₹249`/`₹449` pricing, `BREW10` promo code, 48-hour photo return policies, `support@gutbasket.com`, stove-heat/dry-scoop storage rules, and combined `4–9 business day` delivery promises).
- **How It Was Caught & Fixed:** Caught through user review and targeted KB audits. Replaced `kb-001`–`kb-005` with the exact assignment facts, removed `support@gutbasket.com` from `baseline.py` and `eval/expected.md`, deleted unsupported `kb-extra-*` files, and replaced them with 10 entries derived strictly from `kb-001`–`kb-005` facts and straightforward arithmetic (e.g., 1:8 batch scaling, 100ml/400ml caffeine math).

### 2. Unsupported Coarse-Grind Explanation in Baseline Output (Q8)
- **Context:** Auditing `results/baseline_results.json` against `eval/expected.md` for Q8 (*"Why does Gutbasket recommend coarse-ground coffee for cold brew?"*).
- **What Went Wrong:** `kb-extra-007-water-temperature.md` contained an unverified technical explanation (*"Fine grounds over-extract and become muddy or hard to strain... filtered cold water... smooth, balanced brew"*). Because the baseline sends the entire KB, the model cited that unsupported explanation on Q8 instead of stating the rationale was unavailable.
- **How It Was Caught & Fixed:** Caught during the baseline quality audit (`14/15` with Q8 failing). Deleted `kb-extra-007-water-temperature.md` so no file in `kb/` fabricates a rationale for coarse-ground coffee. In the subsequent optimized run, Q8 correctly abstained and offered customer support (`15/15`).

### 3. TF-IDF Retrieval Ranking Polluted by Generic Terms & Character n-Grams
- **Context:** Auditing `TFIDFRetriever` before running `run_optimized_eval.py`.
- **What Went Wrong:** On Q8, `kb-extra-017-wellness-disclaimer.md` ranked #1 (`0.2962`) above `kb-002-brewing.md` (`0.2519`), and off-topic Q13 matched `kb-extra-017` (`0.2423`). Generic words (`gutbasket`, `recommend`, `product`/`products`) had high IDF because they appeared in few files, and equal-weighted character 3–4 grams outweighed exact word matches.
- **How It Was Caught & Fixed:** Caught by running local retrieval diagnostics across all 15 questions. Fixed in `part-b-brew-buddy/retriever.py` by adding generic brand/meta terms to `_STOPWORDS`, stripping `# KB-XXX:` header prefixes, and weighting word unigrams (`1.0`) and bigrams (`1.3`) above down-weighted character 4-grams (`0.25`). After the fix, Q8 retrieved only cold-brew documents and Q13/Q14 returned `[]`.

---

## Key Decisions Made Against AI-Generated Defaults

### 1. No Invented Details for Hazelnut Product or Customer Reviews (Part A)
- **Decision:** Rather than inventing plausible pricing, pack sizes, ingredients, or sample customer testimonials for `part-a-product-page/data/hazelnut.json` and the Customer Reviews section, we set unconfirmed Hazelnut fields to explicit demo/unconfirmed placeholders (`price: null`, `mrp: null`, `"Demo Template Product"` badge) and built an honest empty state (*"No verified customer reviews yet"*) paired with a clearly labelled `localStorage` **Demo Review Form**.
- **Why It Mattered:** Keeps the frontend reusable across multiple JSON schemas without misrepresenting fabricated marketing claims or fake reviews as verified Gutbasket product data.

### 2. Pure-Python TF-IDF Without Extra Frameworks or LLM Translation Calls (Part B)
- **Decision:** Implemented `retriever.py` using Python's standard library (`math`, `re`, `collections`) with a lightweight Hinglish synonym map + character 4-grams, avoiding FastAPI, heavy ML dependencies, or extra LLM translation calls.
- **Why It Mattered:** Keeps Part B simple, fast, deterministic, and zero-cost for retrieval, directly achieving a **71.9% reduction in input tokens** (`26,632` → `7,475`) while maintaining independent medical safety rules.
