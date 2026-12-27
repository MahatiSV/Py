
import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Settings:
    """Application configuration loaded from environment variables."""

    llm_provider: str = "deterministic"
    openrouter_api_key: str | None = None
    openrouter_model: str = "openrouter/free"

    def validate(self) -> None:
        """Validate provider-specific configuration."""

        supported_providers = {"deterministic", "openrouter"}

        if self.llm_provider not in supported_providers:
            raise ValueError(
                f"Unsupported LLM provider: {self.llm_provider}"
            )

        if (
            self.llm_provider == "openrouter"
            and not self.openrouter_api_key
        ):
            raise ValueError(
                "OPENROUTER_API_KEY is required when using OpenRouter."
            )


def get_settings() -> Settings:
    """Load application settings from environment variables."""

    return Settings(
        llm_provider=os.getenv(
            "LLM_PROVIDER",
            "deterministic",
        ).strip().lower(),
        openrouter_api_key=os.getenv("OPENROUTER_API_KEY"),
        openrouter_model=os.getenv(
            "OPENROUTER_MODEL",
            "openrouter/free",
        ).strip(),
    )
