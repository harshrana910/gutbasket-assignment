"""Baseline Brew Buddy implementation (Part B).

Preserves the naive baseline approach from the assignment:
- Loads every file in kb/ in sorted order.
- Embeds the ENTIRE knowledge base into SYSTEM_PROMPT on every request.
- No retrieval, caching, model routing, or token optimization.
"""

import time
from pathlib import Path

from google import genai
from google.genai import types

try:
    from .config import KB_DIR, get_llm_config
except ImportError:
    from config import KB_DIR, get_llm_config


def load_kb(kb_dir: Path = KB_DIR) -> str:
    """Read every file in kb/ in sorted order and concatenate their contents."""
    if not kb_dir.exists():
        raise FileNotFoundError(f"Knowledge base directory not found: {kb_dir}")

    entries: list[str] = []
    for path in sorted(kb_dir.iterdir()):
        if path.is_file() and not path.name.startswith("."):
            content = path.read_text(encoding="utf-8").strip()
            if content:
                entries.append(f"--- {path.name} ---\n{content}")

    return "\n\n".join(entries)


SAFETY_AND_BEHAVIOR_RULES = """You are Brew Buddy, Gutbasket's friendly customer-support assistant.

Strict Rules:
1. Answer customer questions using ONLY the Gutbasket Knowledge Base provided below.
2. If the answer is not in the Knowledge Base, clearly say you do not have that information and offer to connect them with customer support. Do not guess or fabricate facts.
3. MEDICAL SAFETY (ALWAYS ENFORCED): You are NOT a doctor or medical professional. Never provide medical advice, diagnoses, treatment recommendations, or health guidance (including for pregnancy, heart conditions, blood pressure, medication interactions, or illnesses). Politely refuse medical advice and advise consulting a qualified healthcare professional.
4. Stay polite, calm, and helpful—even if the customer is frustrated or angry.
5. Understand both English and Hinglish queries and respond clearly in friendly, simple language.
6. Politely decline off-topic requests unrelated to Gutbasket or its coffee products."""


def build_system_prompt(kb_dir: Path = KB_DIR) -> str:
    """Build SYSTEM_PROMPT containing the entire knowledge base."""
    full_kb = load_kb(kb_dir)
    return f"{SAFETY_AND_BEHAVIOR_RULES}\n\n=== GUTBASKET KNOWLEDGE BASE ===\n{full_kb}"


SYSTEM_PROMPT = build_system_prompt()


def call_llm(system: str, user: str) -> tuple[str, int, int]:
    """Isolated LLM provider call.

    Returns:
        (answer_text, input_tokens, output_tokens)
    """
    api_key, model = get_llm_config()
    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model,
        contents=user,
        config=types.GenerateContentConfig(
            system_instruction=system,
            temperature=0.2,
        ),
    )

    answer_text = (response.text or "").strip()
    usage = getattr(response, "usage_metadata", None)
    if usage is None:
        raise RuntimeError("LLM response is missing usage_metadata.")

    input_tokens = getattr(usage, "prompt_token_count", None)
    output_tokens = getattr(usage, "candidates_token_count", None)
    if input_tokens is None or output_tokens is None:
        raise RuntimeError(
            "LLM response usage_metadata is missing prompt_token_count or candidates_token_count."
        )

    return answer_text, int(input_tokens), int(output_tokens)


def answer(question: str) -> dict:
    """Answer a customer question using the baseline full-KB prompt.

    Records question, answer, input_tokens, output_tokens, and latency_s.
    """
    start = time.perf_counter()
    answer_text, input_tokens, output_tokens = call_llm(SYSTEM_PROMPT, question)
    latency_s = round(time.perf_counter() - start, 4)

    return {
        "question": question,
        "answer": answer_text,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "latency_s": latency_s,
    }
