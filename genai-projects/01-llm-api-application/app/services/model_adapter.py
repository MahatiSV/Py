
import ssl
from dataclasses import dataclass

import httpx
import truststore
from langchain_openrouter import ChatOpenRouter
from openrouter import OpenRouter

from app.config import Settings


@dataclass(slots=True)
class OpenRouterResources:
    """Own the OpenRouter model and its injected HTTP clients."""

    model: ChatOpenRouter
    sync_client: httpx.Client
    async_client: httpx.AsyncClient

    async def close(self) -> None:
        """Release both HTTP clients during application shutdown."""

        try:
            self.sync_client.close()
        finally:
            await self.async_client.aclose()


async def create_openrouter_resources(
    settings: Settings,
) -> OpenRouterResources:
    """Create OpenRouter with explicitly managed TLS-configured clients."""

    if not settings.openrouter_api_key:
        raise ValueError(
            "OPENROUTER_API_KEY is required to initialize OpenRouter."
        )

    if not settings.openrouter_model:
        raise ValueError(
            "OPENROUTER_MODEL must not be empty."
        )

    ssl_context = truststore.SSLContext(
        ssl.PROTOCOL_TLS_CLIENT
    )

    sync_client = httpx.Client(
        verify=ssl_context,
        follow_redirects=True,
    )

    async_client = httpx.AsyncClient(
        verify=ssl_context,
        follow_redirects=True,
    )

    try:
        openrouter_client = OpenRouter(
            api_key=settings.openrouter_api_key,
            client=sync_client,
            async_client=async_client,
        )

        model = ChatOpenRouter(
            model=settings.openrouter_model,
            client=openrouter_client,
            temperature=0,
            timeout=30,
            max_retries=2,
        )

        return OpenRouterResources(
            model=model,
            sync_client=sync_client,
            async_client=async_client,
        )

    except Exception:
        try:
            sync_client.close()
        finally:
            await async_client.aclose()
        raise
