"""MCP server for browser-agent — 6 tools exposed via stdio."""

import asyncio
import logging
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent))

from fastmcp import FastMCP
from browser_agent.session import BrowserSession
from browser_agent.extractor import extract_content

logging.basicConfig(level=logging.INFO, format="%(name)s %(levelname)s: %(message)s")
logger = logging.getLogger("browser-agent")

mcp = FastMCP("browser-agent")


@mcp.tool()
async def browser_navigate(url: str) -> str:
    """Navigate to a URL and return the page content as markdown."""
    session = BrowserSession.get()
    try:
        title = await session.navigate(url)
        content = await extract_content(session.page)
        return f"# {title}\n\n{content}"
    except Exception as e:
        return f"Error navigating to {url}: {e}"


@mcp.tool()
async def browser_get_content() -> str:
    """Get the current page content as markdown."""
    session = BrowserSession.get()
    try:
        title = await session.page.title()
        content = await extract_content(session.page)
        return f"# {title}\n\n{content}"
    except Exception as e:
        return f"Error getting content: {e}"


@mcp.tool()
async def browser_click(selector: str) -> str:
    """Click an element matching the CSS selector. Returns updated page title."""
    session = BrowserSession.get()
    try:
        title = await session.click(selector)
        content = await extract_content(session.page)
        return f"Clicked: {selector}\n# {title}\n\n{content}"
    except Exception as e:
        return f"Error clicking '{selector}': {e}"


@mcp.tool()
async def browser_type(selector: str, text: str) -> str:
    """Fill an input field matching the CSS selector with the given text."""
    session = BrowserSession.get()
    try:
        title = await session.type_text(selector, text)
        return f"Typed '{text}' into '{selector}'\nPage: {title}"
    except Exception as e:
        return f"Error typing into '{selector}': {e}"


@mcp.tool()
async def browser_scroll(direction: str = "down", amount: int = 400) -> str:
    """Scroll the page up or down. Returns current page title."""
    session = BrowserSession.get()
    try:
        title = await session.scroll(direction, amount)
        return f"Scrolled {direction} by {amount}px\nPage: {title}"
    except Exception as e:
        return f"Error scrolling: {e}"


@mcp.tool()
async def browser_close() -> str:
    """Close the browser session and release resources."""
    session = BrowserSession.get()
    await session.close()
    return "Browser session closed."


def run():
    """Entry point for MCP stdio server."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    run()
