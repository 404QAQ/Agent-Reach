"""Extract page HTML → cleaned markdown using markdownify."""

import re
from playwright.async_api import Page
import markdownify

# Elements to remove before conversion
NOISE_SELECTORS = """
    script, style, noscript, iframe,
    nav, footer, header:not(article header),
    aside, .sidebar, .ad, .ads, .advertisement,
    .cookie-banner, .consent, .popup, .modal,
    .nav, .footer, .header-nav
"""

CAPTCHA_PATTERNS = [
    r"请完成安全验证",
    r"环境异常",
    r"verify.{0,20}human",
    r"captcha",
    r"js_verify",
    r"complete this security check",
]

MAX_CHARS = 50_000


def _is_captcha(html: str) -> bool:
    lower = html.lower()
    return any(re.search(p, lower) for p in CAPTCHA_PATTERNS)


async def extract_content(page: Page) -> str:
    """Extract page body as cleaned markdown."""
    html = await page.content()

    if _is_captcha(html):
        return "⚠️ 检测到验证码/CAPTCHA 页面，无法提取内容。请尝试手动验证或使用 headful 模式。"

    # Use JS to clean the DOM before extraction
    cleaned_html = await page.evaluate("""
        () => {
            // Remove noise elements
            document.querySelectorAll('script, style, noscript, iframe, svg').forEach(el => el.remove());
            // Remove inline event handlers
            document.querySelectorAll('*').forEach(el => {
                for (let i = el.attributes.length - 1; i >= 0; i--) {
                    const name = el.attributes[i].name;
                    if (name.startsWith('on') || name === 'data-ga' || name === 'data-track') {
                        el.removeAttribute(name);
                    }
                }
            });
            // Return body HTML
            return document.body ? document.body.innerHTML : '';
        }
    """)

    if not cleaned_html:
        return "(页面内容为空)"

    md = markdownify.markdownify(
        cleaned_html,
        heading_style="ATX",
        bullets="-",
        strip=["img"],
        strip_comments=True,
    )

    # Collapse multiple blank lines
    md = re.sub(r"\n{3,}", "\n\n", md)
    md = md.strip()

    if len(md) > MAX_CHARS:
        md = md[:MAX_CHARS] + f"\n\n... (内容已截断，共 {len(md)} 字符)"

    return md
