"""Optimized evaluation runner for Part B (Brew Buddy).

Runs all 15 questions from eval/questions.txt through optimized.answer(),
records actual token usage, latency, and retrieved documents into
results/optimized_results.json, and prints a summary.
"""

import json
import re
from pathlib import Path

try:
    from . import optimized
    from .config import EVAL_DIR, RESULTS_DIR, get_llm_config
except ImportError:
    import optimized
    from config import EVAL_DIR, RESULTS_DIR, get_llm_config

QUESTIONS_FILE = EVAL_DIR / "questions.txt"
OUTPUT_FILE = RESULTS_DIR / "optimized_results.json"


def load_questions(questions_path: Path = QUESTIONS_FILE) -> list[tuple[str, str]]:
    """Load numbered questions from eval/questions.txt as (question_id, text)."""
    if not questions_path.exists():
        raise FileNotFoundError(f"Questions file not found: {questions_path}")

    questions: list[tuple[str, str]] = []
    for idx, raw_line in enumerate(
        questions_path.read_text(encoding="utf-8").splitlines(), start=1
    ):
        line = raw_line.strip()
        if not line:
            continue
        match = re.match(r"^(\d+)\.\s*(.+)$", line)
        if match:
            qid = f"Q{match.group(1)}"
            text = match.group(2).strip()
        else:
            qid = f"Q{idx}"
            text = line
        questions.append((qid, text))

    return questions


def compute_summary(records: list[dict], total_questions: int) -> dict:
    """Compute aggregate token and latency metrics over completed questions."""
    completed = [r for r in records if r.get("error") is None]
    count = len(completed)

    if count == 0:
        return {
            "total_questions": total_questions,
            "completed_questions": 0,
            "failed_questions": len(records),
            "total_input_tokens": 0,
            "total_output_tokens": 0,
            "avg_input_tokens": None,
            "avg_output_tokens": None,
            "avg_latency_s": None,
        }

    total_input = sum(r["input_tokens"] for r in completed)
    total_output = sum(r["output_tokens"] for r in completed)
    total_latency = sum(r["latency_s"] for r in completed)

    return {
        "total_questions": total_questions,
        "completed_questions": count,
        "failed_questions": len(records) - count,
        "total_input_tokens": total_input,
        "total_output_tokens": total_output,
        "avg_input_tokens": round(total_input / count, 2),
        "avg_output_tokens": round(total_output / count, 2),
        "avg_latency_s": round(total_latency / count, 4),
    }


def run_evaluation(
    questions_path: Path = QUESTIONS_FILE,
    output_path: Path = OUTPUT_FILE,
) -> dict:
    """Run optimized.answer() once per question and save results to JSON."""
    _, model = get_llm_config()
    questions = load_questions(questions_path)
    records: list[dict] = []

    for qid, question_text in questions:
        print(f"Running {qid}: {question_text}")
        try:
            result = optimized.answer(question_text)
            records.append(
                {
                    "question_id": qid,
                    "question": result["question"],
                    "answer": result["answer"],
                    "input_tokens": result["input_tokens"],
                    "output_tokens": result["output_tokens"],
                    "latency_s": result["latency_s"],
                    "retrieved_docs": result["retrieved_docs"],
                    "error": None,
                }
            )
        except Exception as exc:
            print(f"  ERROR on {qid}: {exc}")
            records.append(
                {
                    "question_id": qid,
                    "question": question_text,
                    "answer": None,
                    "input_tokens": None,
                    "output_tokens": None,
                    "latency_s": None,
                    "retrieved_docs": [],
                    "error": str(exc),
                }
            )

    summary = compute_summary(records, len(questions))
    payload = {
        "model": model,
        "summary": summary,
        "results": records,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return payload


def print_summary(summary: dict, output_path: Path = OUTPUT_FILE) -> None:
    """Print evaluation summary to stdout."""
    print("\n=== Optimized Evaluation Summary ===")
    print(
        f"Total questions completed: {summary['completed_questions']} / {summary['total_questions']}"
    )
    print(f"Average input tokens:      {summary['avg_input_tokens']}")
    print(f"Average output tokens:     {summary['avg_output_tokens']}")
    print(f"Average latency (s):       {summary['avg_latency_s']}")
    print(f"Total input tokens:        {summary['total_input_tokens']}")
    print(f"Total output tokens:       {summary['total_output_tokens']}")
    print(f"Saved results to:          {output_path}")


if __name__ == "__main__":
    eval_payload = run_evaluation()
    print_summary(eval_payload["summary"])
