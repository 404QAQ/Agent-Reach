"""Playwright browser session manager with automatic lifecycle."""

import asyncio
import logging
from playwright.async_api import async_playwright, Browser, BrowserContext, Page

logger = logging.getLogger(__name__)


class BrowserSession:
    """Singleton browser session shared across all MCP tool calls."""

    _instance = None

    def __init__(self):
        self._pw = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None

    @classmethod
    def get(cls) -> "BrowserSession":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    async def ensure_browser(self, headless: bool = True):
        if self._browser and self._browser.is_connected():
            return
        self._pw = await async_playwright().start()
        self._browser = await self._pw.chromium.launch(headless=headless)
        self._context = await self._browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        )
        self._page = await self._context.new_page()

    @property
    def page(self) -> Page:
        if self._page is None:
            raise RuntimeError("Browser not initialized. Call navigate first.")
        return self._page

    async def navigate(self, url: str, timeout: int = 30000) -> str:
        await self.ensure_browser()
        await self._page.goto(url, wait_until="domcontentloaded", timeout=timeout)
        # Wait a bit for lazy JS rendering
        await self._page.wait_for_timeout(1000)
        return await self._page.title()

    async def click(self, selector: str) -> str:
        await self.page.click(selector, timeout=10000)
        await self.page.wait_for_timeout(500)
        return await self.page.title()

    async def type_text(self, selector: str, text: str) -> str:
        await self.page.fill(selector, text, timeout=10000)
        await self.page.wait_for_timeout(300)
        return await self.page.title()

    async def scroll(self, direction: str, amount: int = 400) -> str:
        js = f"window.scrollBy(0, {'-' if direction == 'up' else ''}{amount})"
        await self.page.evaluate(js)
        await self.page.wait_for_timeout(300)
        return await self.page.title()

    async def close(self):
        if self._browser and self._browser.is_connected():
            await self._browser.close()
        if self._pw:
            await self._pw.stop()
        self._browser = None
        self._context = None
        self._page = None
        self._pw = None
        BrowserSession._instance = None
