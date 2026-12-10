# AGENTS.md — Project Instructions & Development Rules

This file defines the coding standards, architecture constraints, and AI collaboration rules for the Gutbasket Associate Software Engineer Internship take-home assignment.

## 1. Priorities & Scope
1. **Priority 1 — Part B (`part-b-brew-buddy/`):** Mandatory, optimized AI customer-support assistant (**Brew Buddy**).
2. **Priority 2 — Part A (`part-a-product-page/`):** Reusable, JSON-driven ecommerce product page.

## 2. Technology & Architecture Constraints
- **Part B (Python):**
  - Use simple, modular Python. Do **not** introduce FastAPI or unnecessary backend frameworks.
  - Preserve the original baseline approach provided in the assignment PDF.
  - Implement **TF-IDF-based knowledge retrieval** as the primary cost/token optimization technique.
  - Test TF-IDF retrieval with **Hinglish queries** as well as standard English queries.
  - **Medical Safety Rule:** Brew Buddy's medical safety instructions must be enforced **independently** of retrieved knowledge. It must **never** provide medical advice.
- **Part A (Vanilla Web):**
  - Use vanilla **HTML, CSS, and JavaScript** only. Do **not** introduce React or Node.js unless explicitly approved.
  - Support separate product JSON files (`part-a-product-page/data/classic.json` and `hazelnut.json`) and promotional banner configuration (`part-a-product-page/config/offer.json`).

## 3. Development & Evaluation Rules
- **No Hardcoded Secrets:** Load all API keys and configuration from environment variables (`.env` locally, documented in `.env.example`).
- **No Fabricated Measurements:** Never fabricate test results, latency numbers, or LLM token usage. Record actual API token usage in `results/results_baseline.json` and `results/results_improved.json`.
- **Fair Evaluation:** Run the exact same 15 questions from `eval/questions.txt` for both baseline and improved evaluations, scored against `eval/expected.md`.
- **Testing:** Write meaningful, deterministic unit tests (e.g., `pytest`) covering retrieval, Hinglish queries, medical safety guardrails, config loading, and mocked LLM edge cases.
- **Documentation & Logging:**
  - Document actual AI mistakes, corrections, and technical decisions in `AI_NOTES.md` (never invent entries).
  - Save actual AI development session logs in `ai-logs/`.
- **Incremental Workflow:** Do not implement everything at once; explain important technical decisions and wait for approval before major changes.
