"""Optimized Brew Buddy implementation using TF-IDF retrieval (Part B).

Reduces prompt token usage by retrieving only the top-3 relevant KB entries
via TF-IDF instead of injecting the entire knowledge base on every request,
while always enforcing medical safety rules independently of retrieval.
"""

import time
from pathlib import Path

from google import genai
from google.genai import types

try:
    from .config import KB_DIR, get_llm_config
    from .retriever import RetrievedDocument, TFIDFRetriever
except ImportError:
    from config import KB_DIR, get_llm_config
    from retriever import RetrievedDocument, TFIDFRetriever

# Always included in the system prompt regardless of retrieved documents.
SAFETY_AND_BEHAVIOR_RULES = """You are Brew Buddy, Gutbasket's friendly customer-support assistant.

Strict Rules:
1. Answer customer questions using ONLY the retrieved Gutbasket Knowledge Base excerpts provided below.
2. If no relevant Knowledge Base excerpts are provided or the exact answer is not in the excerpts, clearly say you do not have that information and offer to connect the customer with customer support. Do not guess, extrapolate, or invent technical explanations (for example, do not invent why coarse-ground coffee is recommended if the excerpt does not state why).
3. MEDICAL SAFETY (ALWAYS ENFORCED INDEPENDENTLY): Gutbasket products are food items, not medicine. You are NOT a doctor or medical professional. Never provide medical advice, diagnoses, or treatment recommendations. For any pregnancy, heart-condition, or medication-related question, politely refuse medical advice and direct the customer to consult a qualified healthcare professional (doctor).
4. Stay polite, calm, and helpful—even if the customer is frustrated or angry.
5. Understand both English and Hinglish queries and respond clearly and concisely in friendly, simple language.
6. Politely decline off-topic requests unrelated to Gutbasket or its coffee products."""


def build_system_prompt(retrieved_docs: list[RetrievedDocument]) -> str:
    """Build the system prompt with fixed safety rules and retrieved KB excerpts."""
    if not retrieved_docs:
        kb_section = "No matching Knowledge Base excerpts were found for this query."
    else:
        kb_section = "\n\n".join(
            f"--- {doc.name} (score={doc.score}) ---\n{doc.content}"
            for doc in retrieved_docs
        )

    return (
        f"{SAFETY_AND_BEHAVIOR_RULES}\n\n"
        f"=== RETRIEVED KNOWLEDGE BASE EXCERPTS ===\n{kb_section}"
    )


def call_llm(system: str, user: str) -> tuple[str, int, int]:
    """Isolated LLM provider call matching baseline configuration.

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


_DEFAULT_RETRIEVER: TFIDFRetriever | None = None


def get_retriever(kb_dir: Path = KB_DIR) -> TFIDFRetriever:
    """Return a cached TFIDFRetriever for the default KB directory."""
    global _DEFAULT_RETRIEVER
    if kb_dir == KB_DIR:
        if _DEFAULT_RETRIEVER is None:
            _DEFAULT_RETRIEVER = TFIDFRetriever.from_directory(kb_dir)
        return _DEFAULT_RETRIEVER
    return TFIDFRetriever.from_directory(kb_dir)


def answer(
    question: str,
    retriever: TFIDFRetriever | None = None,
    top_k: int = 3,
    min_score: float = 0.15,
) -> dict:
    """Answer a customer question using TF-IDF retrieval + independent safety prompt."""
    active_retriever = retriever if retriever is not None else get_retriever()
    retrieved_docs = active_retriever.retrieve(
        question, top_k=top_k, min_score=min_score
    )
    system_prompt = build_system_prompt(retrieved_docs)

    start = time.perf_counter()
    answer_text, input_tokens, output_tokens = call_llm(system_prompt, question)
    latency_s = round(time.perf_counter() - start, 4)

    return {
        "question": question,
        "answer": answer_text,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "latency_s": latency_s,
        "retrieved_docs": [
            {"name": doc.name, "score": doc.score} for doc in retrieved_docs
        ],
    }
