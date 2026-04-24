#!/usr/bin/env python3
"""CLI entry: quick browser navigation without MCP layer."""

import argparse
import asyncio
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))

from browser_agent.session import BrowserSession
from browser_agent.extractor import extract_content


async def main():
    parser = argparse.ArgumentParser(description="Quick browser navigation")
    parser.add_argument("url", help="URL to navigate to")
    parser.add_argument("--headless", action="store_true", default=True)
    args = parser.parse_args()

    session = BrowserSession.get()
    try:
        title = await session.navigate(args.url, headless=args.headless)
        content = await extract_content(session.page)
        print(f"# {title}\n\n{content}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        await session.close()


if __name__ == "__main__":
    asyncio.run(main())
