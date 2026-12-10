"""Unit tests for the Part B Brew Buddy baseline implementation."""

import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

BREW_BUDDY_DIR = Path(__file__).resolve().parent.parent
if str(BREW_BUDDY_DIR) not in sys.path:
    sys.path.insert(0, str(BREW_BUDDY_DIR))

import baseline  # noqa: E402


def test_load_kb_reads_all_files_in_sorted_order(tmp_path: Path) -> None:
    (tmp_path / "b-second.md").write_text("Second entry", encoding="utf-8")
    (tmp_path / "a-first.md").write_text("First entry", encoding="utf-8")
    (tmp_path / "c-third.md").write_text("Third entry", encoding="utf-8")

    result = baseline.load_kb(tmp_path)

    pos_a = result.index("a-first.md")
    pos_b = result.index("b-second.md")
    pos_c = result.index("c-third.md")
    assert pos_a < pos_b < pos_c
    assert "First entry" in result
    assert "Second entry" in result
    assert "Third entry" in result


def test_load_kb_ignores_hidden_files(tmp_path: Path) -> None:
    (tmp_path / ".hidden.md").write_text("Should be ignored", encoding="utf-8")
    (tmp_path / "visible.md").write_text("Visible content", encoding="utf-8")

    result = baseline.load_kb(tmp_path)

    assert ".hidden.md" not in result
    assert "Should be ignored" not in result
    assert "visible.md" in result
    assert "Visible content" in result


def test_build_system_prompt_includes_entire_kb(tmp_path: Path) -> None:
    (tmp_path / "kb-001.md").write_text("Alpha rule", encoding="utf-8")
    (tmp_path / "kb-002.md").write_text("Beta rule", encoding="utf-8")

    prompt = baseline.build_system_prompt(tmp_path)

    assert "MEDICAL SAFETY" in prompt
    assert "Alpha rule" in prompt
    assert "Beta rule" in prompt


def test_answer_passes_full_system_prompt_to_call_llm() -> None:
    with patch.object(
        baseline, "call_llm", return_value=("Test reply", 120, 15)
    ) as mock_call_llm:
        baseline.answer("How do I store coffee?")

    mock_call_llm.assert_called_once_with(
        baseline.SYSTEM_PROMPT, "How do I store coffee?"
    )


def test_answer_returns_required_fields_and_measures_latency() -> None:
    with (
        patch.object(baseline, "call_llm", return_value=("Strain before serving.", 100, 12)),
        patch.object(baseline.time, "perf_counter", side_effect=[10.0, 10.25]),
    ):
        result = baseline.answer("What should I do after steeping?")

    assert result == {
        "question": "What should I do after steeping?",
        "answer": "Strain before serving.",
        "input_tokens": 100,
        "output_tokens": 12,
        "latency_s": 0.25,
    }


def test_call_llm_extracts_actual_token_counts() -> None:
    mock_response = SimpleNamespace(
        text="  Refrigerate at 2-6C.  ",
        usage_metadata=SimpleNamespace(
            prompt_token_count=345,
            candidates_token_count=28,
        ),
    )
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response

    with (
        patch.object(baseline, "get_llm_config", return_value=("fake-key", "fake-model")),
        patch.object(baseline.genai, "Client", return_value=mock_client),
    ):
        answer_text, input_tokens, output_tokens = baseline.call_llm("sys", "user")

    assert answer_text == "Refrigerate at 2-6C."
    assert input_tokens == 345
    assert output_tokens == 28


def test_call_llm_raises_when_usage_metadata_missing() -> None:
    mock_response = SimpleNamespace(text="Hello", usage_metadata=None)
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response

    with (
        patch.object(baseline, "get_llm_config", return_value=("fake-key", "fake-model")),
        patch.object(baseline.genai, "Client", return_value=mock_client),
        pytest.raises(RuntimeError, match="usage_metadata"),
    ):
        baseline.call_llm("sys", "user")


@pytest.mark.parametrize(
    "prompt_tokens,candidates_tokens",
    [
        (None, 20),
        (100, None),
        (None, None),
    ],
)
def test_call_llm_raises_when_either_token_count_missing(
    prompt_tokens: int | None, candidates_tokens: int | None
) -> None:
    mock_response = SimpleNamespace(
        text="Hello",
        usage_metadata=SimpleNamespace(
            prompt_token_count=prompt_tokens,
            candidates_token_count=candidates_tokens,
        ),
    )
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response

    with (
        patch.object(baseline, "get_llm_config", return_value=("fake-key", "fake-model")),
        patch.object(baseline.genai, "Client", return_value=mock_client),
        pytest.raises(RuntimeError, match="prompt_token_count or candidates_token_count"),
    ):
        baseline.call_llm("sys", "user")
