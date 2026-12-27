
import json
from collections.abc import Iterator
from dataclasses import dataclass

from langchain_core.messages import AIMessage, AIMessageChunk
from langchain_core.output_parsers import (
    PydanticOutputParser,
    StrOutputParser,
)
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import (
    RunnableGenerator,
    RunnableLambda,
)

from app.schemas import StructuredAnswer


@dataclass(slots=True)
class LLMService:
    """Encapsulate the text, structured and streaming workflows."""

    model_name: str
    text_chain: object
    structured_chain: object
    streaming_chain: object

    def generate_answer(self, question: str) -> str:
        return self.text_chain.invoke({"question": question})

    def generate_structured_answer(
        self,
        question: str,
    ) -> StructuredAnswer:
        return self.structured_chain.invoke({"question": question})

    def stream_answer(self, question: str) -> Iterator[str]:
        yield from self.streaming_chain.stream({"question": question})


prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a helpful technical learning assistant. "
            "Provide clear and concise explanations.",
        ),
        ("human", "{question}"),
    ]
)


def _extract_question(prompt_value) -> str:
    return str(prompt_value.messages[-1].content)


def _generate_deterministic_answer(prompt_value) -> AIMessage:
    question = _extract_question(prompt_value)

    answer = (
        "This is a deterministic demonstration response. "
        f"Your question was: {question}. "
        "A real language model can replace this adapter "
        "when provider integration is enabled."
    )

    return AIMessage(content=answer)


def _stream_deterministic_answer(
    inputs: Iterator,
) -> Iterator[AIMessageChunk]:
    for prompt_value in inputs:
        message = _generate_deterministic_answer(prompt_value)

        for index, word in enumerate(str(message.content).split()):
            chunk = word if index == 0 else f" {word}"
            yield AIMessageChunk(content=chunk)


def _generate_structured_response(prompt_value) -> str:
    question = _extract_question(prompt_value)

    response = {
        "answer": f"Structured demonstration response for: {question}",
        "key_points": [
            "The response is generated deterministically.",
            "The output follows a defined schema.",
            "Pydantic validates the response.",
        ],
        "confidence": 1.0,
    }

    return json.dumps(response)


def create_llm_service(
    model=None,
    model_name: str | None = None,
    provider: str = "deterministic",
) -> LLMService:
    """Build the LLM workflows around the selected model."""

    structured_parser = PydanticOutputParser(
        pydantic_object=StructuredAnswer
    )

    if provider == "openrouter":
        if model is None:
            raise ValueError("An OpenRouter model must be provided.")

        if not model_name:
            raise ValueError("An OpenRouter model name must be provided.")

        text_chain = prompt | model | StrOutputParser()

        structured_prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are a helpful technical learning assistant. "
                    "Answer clearly and concisely.\n\n"
                    "Follow these output format instructions:\n"
                    "{format_instructions}",
                ),
                ("human", "{question}"),
            ]
        ).partial(
            format_instructions=structured_parser.get_format_instructions()
        )

        structured_chain = (
            structured_prompt
            | model
            | StrOutputParser()
            | structured_parser
        )

        streaming_chain = prompt | model | StrOutputParser()

    else:
        deterministic_model = RunnableLambda(
            _generate_deterministic_answer
        )

        text_chain = prompt | deterministic_model | StrOutputParser()

        structured_chain = (
            prompt
            | RunnableLambda(_generate_structured_response)
            | structured_parser
        )

        streaming_chain = (
            prompt
            | RunnableGenerator(_stream_deterministic_answer)
            | StrOutputParser()
        )

        model_name = "deterministic-demo-model"

    return LLMService(
        model_name=model_name,
        text_chain=text_chain,
        structured_chain=structured_chain,
        streaming_chain=streaming_chain,
    )
