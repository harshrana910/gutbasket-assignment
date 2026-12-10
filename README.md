# Gutbasket Take-Home Assignment

Associate Software Engineer Internship technical assignment consisting of two parts:

1. **Part B (`part-b-brew-buddy/`):** *Brew Buddy* — an optimized Python AI customer-support assistant using TF-IDF knowledge retrieval, independent medical safety guardrails, and reproducible token/cost evaluation.
2. **Part A (`part-a-product-page/`):** A reusable, JSON-driven ecommerce product page built with vanilla HTML, CSS, and JavaScript (`classic.json`, `hazelnut.json`, and `offer.json`).

## Repository Structure

```text
gutbasket-assignment/
├── .env.example              # Environment variable placeholders
├── .gitignore                # Git ignore rules
├── AGENTS.md                 # Project instructions and development rules
├── AI_NOTES.md               # Log of actual AI decisions and mistakes
├── README.md                 # Project overview and setup
├── kb/                       # Knowledge base entries for Brew Buddy
├── eval/                     # 15 evaluation questions and expected criteria
├── results/                  # Baseline and improved evaluation outputs
├── ai-logs/                  # Actual AI development session logs
├── part-b-brew-buddy/        # Part B: Python assistant & tests
└── part-a-product-page/      # Part A: Vanilla HTML/CSS/JS product page
```

## Environment Setup (Python)

1. Create and activate a virtual environment:
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
2. Copy `.env.example` to `.env` and add your API key:
   ```powershell
   Copy-Item .env.example .env
   ```

*(Detailed run and test commands will be added as Part B and Part A are implemented.)*
