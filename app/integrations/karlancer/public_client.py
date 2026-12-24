import httpx

from app.core.config import settings
from app.core.exceptions import KarlancerConnectionError


class KarlancerPublicClient:

    def __init__(self, timeout: float = 15.0):
        self.timeout = timeout
        self._client: httpx.AsyncClient | None = None

    async def start(self) -> None:
        if self._client is not None:
            return

        try:
            self._client = httpx.AsyncClient(
                base_url=settings.KARLANCER_BASE_URL,
                timeout=self.timeout,
                follow_redirects=True,
                headers={
                    "User-Agent": "FreelanceAI-Agent/1.0"
                },
            )

        except httpx.HTTPError as exc:
            raise KarlancerConnectionError(
                f"Failed to initialize HTTP client: {exc}"
            ) from exc

    async def get(self, url: str) -> httpx.Response:
        if self._client is None:
            raise KarlancerConnectionError(
                "HTTP client has not been started."
            )

        try:
            response = await self._client.get(url)
            response.raise_for_status()

            return response

        except httpx.HTTPError as exc:
            raise KarlancerConnectionError(
                f"HTTP request failed: {exc}"
            ) from exc

    async def close(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None
