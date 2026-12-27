
import pytest

from app.services.llm_service import create_llm_service


@pytest.fixture
def llm_service():
    """Create the offline deterministic service."""

    return create_llm_service()


def test_generate_answer_returns_text(llm_service):
    result = llm_service.generate_answer("What is an LLM?")

    assert isinstance(result, str)
    assert "What is an LLM?" in result


def test_structured_answer_returns_valid_schema(llm_service):
    result = llm_service.generate_structured_answer(
        "Explain transformers"
    )

    assert result.answer
    assert len(result.key_points) == 3
    assert 0 <= result.confidence <= 1


def test_stream_returns_multiple_chunks(llm_service):
    chunks = list(llm_service.stream_answer("Explain LangChain"))

    assert len(chunks) > 1
    assert all(isinstance(chunk, str) for chunk in chunks)

    complete_response = "".join(chunks)

    assert "Explain LangChain" in complete_response


def test_openrouter_requires_model():
    with pytest.raises(
        ValueError,
        match="An OpenRouter model must be provided",
    ):
        create_llm_service(provider="openrouter")