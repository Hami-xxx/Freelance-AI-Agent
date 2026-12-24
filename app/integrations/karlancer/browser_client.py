from pathlib import Path

from playwright.async_api import (
    async_playwright,
    Playwright,
    Browser,
    BrowserContext,
    Page,
)

from app.core.exceptions import KarlancerConnectionError

BASE_DIR = Path(__file__).resolve().parent
AUTH_FILE = BASE_DIR / "auth_state.json"

class KarlancerBrowserClient:
    def __init__(
        self,
        storage_state_path: str = str(AUTH_FILE),
        headless: bool = False,
    ):
        self.storage_state_path = Path(storage_state_path)
        self.headless = headless

        self._playwright: Playwright | None = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None

    @property
    def page(self) -> Page:
        if self._page is None:
            raise KarlancerConnectionError(
                "Browser has not been started."
            )

        return self._page

    async def start(self) -> Page:
        if self._page is not None:
            return self._page

        if not self.storage_state_path.is_file():
            raise KarlancerConnectionError(
                f"Storage state file not found: "
                f"{self.storage_state_path}"
            )

        try:
            self._playwright = await async_playwright().start()

            self._browser = await self._playwright.chromium.launch(
                headless=self.headless
            )

            self._context = await self._browser.new_context(
                storage_state=str(self.storage_state_path)
            )

            self._page = await self._context.new_page()

            return self._page

        except Exception as exc:
            try:
                await self.close()
            except Exception:
                pass

            raise KarlancerConnectionError(
                f"Failed to start Karlancer browser: {exc}"
            ) from exc

    async def close(self) -> None:
        try:
            if self._context is not None:
                await self._context.close()
        finally:
            self._context = None
            self._page = None

            try:
                if self._browser is not None:
                    await self._browser.close()
            finally:
                self._browser = None

                try:
                    if self._playwright is not None:
                        await self._playwright.stop()
                finally:
                    self._playwright = None
