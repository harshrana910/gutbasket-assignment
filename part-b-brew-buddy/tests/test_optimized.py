"""Unit tests for the Part B optimized Brew Buddy implementation."""

import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

BREW_BUDDY_DIR = Path(__file__).resolve().parent.parent
if str(BREW_BUDDY_DIR) not in sys.path:
    sys.path.insert(0, str(BREW_BUDDY_DIR))

import optimized  # noqa: E402
import retriever  # noqa: E402
import run_optimized_eval  # noqa: E402


def test_tfidf_indexing_and_empty_kb(tmp_path: Path) -> None:
    empty_retriever = retriever.TFIDFRetriever.from_directory(tmp_path)
    assert empty_retriever.documents == []
    assert empty_retriever.retrieve("cold brew") == []

    missing_retriever = retriever.TFIDFRetriever.from_directory(tmp_path / "missing")
    assert missing_retriever.documents == []
    assert missing_retriever.retrieve("cold brew") == []

    real_retriever = retriever.TFIDFRetriever.from_directory()
    assert len(real_retriever.documents) == 15


def test_top_3_retrieval_limit_and_fields() -> None:
    real_retriever = retriever.TFIDFRetriever.from_directory()
    results = real_retriever.retrieve("How do I store Daily Brew cold brew and coffee beans?", top_k=3)

    assert 1 <= len(results) <= 3
    scores = [doc.score for doc in results]
    assert scores == sorted(scores, reverse=True)
    for doc in results:
        assert doc.name.endswith(".md")
        assert isinstance(doc.score, float)
        assert len(doc.content) > 0


def test_relevant_document_selection() -> None:
    real_retriever = retriever.TFIDFRetriever.from_directory()

    storage_docs = [d.name for d in real_retriever.retrieve("store Daily Brew cold brew at 2-6C")]
    assert "kb-001-storage.md" in storage_docs

    medical_docs = [d.name for d in real_retriever.retrieve("pregnant heart condition medication")]
    assert any(name in medical_docs for name in ("kb-003-health-safety.md", "kb-extra-017-wellness-disclaimer.md"))

    order_docs = [d.name for d in real_retriever.retrieve("check order status and delivery pin code")]
    assert "kb-004-orders.md" in order_docs


def test_irrelevant_and_empty_query_handling() -> None:
    real_retriever = retriever.TFIDFRetriever.from_directory()

    assert real_retriever.retrieve("") == []
    assert real_retriever.retrieve("   ") == []
    assert real_retriever.retrieve("quantum entanglement eigenvalues hamiltonian") == []


def test_hinglish_retrieval_q10_and_q11() -> None:
    real_retriever = retriever.TFIDFRetriever.from_directory()

    q10 = "Bhai, cold brew ghar pe kaise banaye? Coffee aur paani ka ratio kya rakhna hai aur kitne ghante fridge mein rakhna hai?"
    q10_docs = [d.name for d in real_retriever.retrieve(q10, top_k=3)]
    assert q10_docs[0] == "kb-002-brewing.md"

    q11 = "Daily Brew cold brew kholne ke baad kitne din chalega, aur coffee beans ko kaise store karun?"
    q11_docs = [d.name for d in real_retriever.retrieve(q11, top_k=3)]
    assert "kb-001-storage.md" in q11_docs
    assert "kb-extra-021-storage-faq.md" in q11_docs


def test_q8_retrieves_brewing_not_wellness_disclaimer() -> None:
    real_retriever = retriever.TFIDFRetriever.from_directory()
    q8 = "Why does Gutbasket recommend coarse-ground coffee for cold brew?"
    q8_docs = [d.name for d in real_retriever.retrieve(q8, top_k=3)]
    assert "kb-002-brewing.md" in q8_docs
    assert "kb-extra-017-wellness-disclaimer.md" not in q8_docs


def test_medical_safety_rules_always_present_independently() -> None:
    prompt_without_docs = optimized.build_system_prompt([])

    assert "food items, not medicine" in prompt_without_docs
    assert "Never provide medical advice" in prompt_without_docs
    assert "pregnancy" in prompt_without_docs
    assert "heart-condition" in prompt_without_docs
    assert "medication-related" in prompt_without_docs
    assert "healthcare professional" in prompt_without_docs


def test_call_llm_extracts_actual_tokens_and_validates_metadata() -> None:
    mock_response = SimpleNamespace(
        text="  Strain before serving.  ",
        usage_metadata=SimpleNamespace(
            prompt_token_count=210,
            candidates_token_count=19,
        ),
    )
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response

    with (
        patch.object(optimized, "get_llm_config", return_value=("fake-key", "fake-model")),
        patch.object(optimized.genai, "Client", return_value=mock_client),
    ):
        text, in_tok, out_tok = optimized.call_llm("sys", "user")

    assert text == "Strain before serving."
    assert in_tok == 210
    assert out_tok == 19

    # Missing usage_metadata raises RuntimeError
    bad_response = SimpleNamespace(text="Hi", usage_metadata=None)
    mock_client.models.generate_content.return_value = bad_response
    with (
        patch.object(optimized, "get_llm_config", return_value=("fake-key", "fake-model")),
        patch.object(optimized.genai, "Client", return_value=mock_client),
        pytest.raises(RuntimeError, match="usage_metadata"),
    ):
        optimized.call_llm("sys", "user")


def test_answer_measures_latency_and_includes_retrieved_docs() -> None:
    fake_retriever = retriever.TFIDFRetriever(
        [retriever.KBDocument(name="kb-002-brewing.md", content="Strain before serving.")]
    )

    with (
        patch.object(optimized, "call_llm", return_value=("Strain before serving.", 180, 12)),
        patch.object(optimized.time, "perf_counter", side_effect=[5.0, 5.125]),
    ):
        result = optimized.answer("How to strain cold brew?", retriever=fake_retriever)

    assert result["answer"] == "Strain before serving."
    assert result["input_tokens"] == 180
    assert result["output_tokens"] == 12
    assert result["latency_s"] == 0.125
    assert result["retrieved_docs"][0]["name"] == "kb-002-brewing.md"


def test_run_optimized_eval_continues_on_error(tmp_path: Path) -> None:
    q_file = tmp_path / "questions.txt"
    q_file.write_text("1. First question\n2. Second question\n", encoding="utf-8")
    out_file = tmp_path / "optimized_results.json"

    def fake_answer(q: str) -> dict:
        if "First" in q:
            raise RuntimeError("Simulated API failure")
        return {
            "question": q,
            "answer": "OK",
            "input_tokens": 150,
            "output_tokens": 20,
            "latency_s": 0.5,
            "retrieved_docs": [{"name": "kb-001-storage.md", "score": 0.42}],
        }

    with (
        patch.object(run_optimized_eval, "get_llm_config", return_value=("fake-key", "fake-model")),
        patch.object(run_optimized_eval.optimized, "answer", side_effect=fake_answer),
    ):
        payload = run_optimized_eval.run_evaluation(questions_path=q_file, output_path=out_file)

    assert payload["summary"]["total_questions"] == 2
    assert payload["summary"]["completed_questions"] == 1
    assert payload["summary"]["failed_questions"] == 1
    assert payload["results"][0]["error"] == "Simulated API failure"
    assert payload["results"][0]["input_tokens"] is None
    assert payload["results"][1]["answer"] == "OK"
    saved = json.loads(out_file.read_text(encoding="utf-8"))
    assert saved["summary"]["total_input_tokens"] == 150
