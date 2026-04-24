# 浏览器交互 (Browser Agent)

Playwright 驱动的 DOM 级浏览器交互，支持 JS 渲染页面、点击、滚动、填表等操作。

## MCP 工具

通过 `mcporter` 调用，所有工具共享同一个浏览器会话（cookie/登录态保持）。

```bash
# 导航到 URL 并获取页面内容
mcporter call 'browser-agent.browser_navigate(url: "https://example.com")'

# 获取当前页面内容
mcporter call 'browser-agent.browser_get_content()'

# 点击页面元素
mcporter call 'browser-agent.browser_click(selector: ".load-more")'

# 填写输入框
mcporter call 'browser-agent.browser_type(selector: "input[name=q]", text: "搜索内容")'

# 滚动页面
mcporter call 'browser-agent.browser_scroll(direction: "down")'
mcporter call 'browser-agent.browser_scroll(direction: "up", amount: 800)'

# 关闭浏览器会话
mcporter call 'browser-agent.browser_close()'
```

## CLI 快捷

```bash
python3 ~/.agent-reach/tools/browser-agent/main.py "https://example.com"
```

## 适用场景

| 场景 | 推荐工具 | 原因 |
|------|---------|------|
| 静态网页/文章 | Jina Reader (`curl r.jina.ai`) | 更快更轻量 |
| JS 渲染/SPA 页面 | browser-agent | Jina 无法执行 JS |
| 需要交互的页面 | browser-agent (click/scroll/type) | 可操作页面元素 |
| 反爬较弱的网站 | browser-agent | 模拟真实浏览器 |
| 需要登录的页面 | browser-agent | 会话保持，先手动登录后自动化 |
| 微信公众号 | Exa 或 Camoufox | 已有专门工具 |

## 选择器示例

```
# 按 ID
#search-button

# 按 class
.load-more

# 按标签
button

# 按属性
input[name="email"]
a[href*="github"]

# 组合
#main-content .article h2
```

## 注意事项

- **会话自动保持**: 同一 mcporter 调用过程中，导航/点击/滚动共享 cookie 和登录态
- **内容上限**: 提取内容限制为 50K 字符，超出部分会被截断
- **CAPTCHA 检测**: 自动识别验证码页面并返回警告，不会静默失败
- **超时**: 页面加载超时 30 秒，交互超时 10 秒
- **用完关闭**: 长时间操作后调用 `browser_close()` 释放资源
