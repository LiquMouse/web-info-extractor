# web-info-extractor

一个简单的 Python 网页信息提取工具：获取指定 URL 的 HTML，解析并输出网页标题、去重后的有效 HTTP(S) 超链接列表及链接数量。

## 功能

- 使用 `requests` 发送带超时的 HTTP 请求，并调用 `raise_for_status()` 检查响应状态。
- 使用 `beautifulsoup4` 解析 HTML。
- 提取 `<title>` 文本，缺少标题时返回空字符串。
- 提取 `<a>` 标签中的 `href`，通过 `urllib.parse.urljoin` 转换为绝对 URL，仅保留 `http`/`https` 链接，并按首次出现顺序去重。
- 无有效链接时返回空链接列表；请求失败时抛出保留异常链的 `FetchError`。
- 提供可注入 `requests.Session` 的 `WebInfoExtractor` 类和纯解析函数 `parse_html`。

## 环境与运行

要求 Python 3.11+，使用 `uv` 管理环境：

```bash
uv sync
uv run web-info-extractor
```

命令启动后提示输入 URL，输出示例：

```text
URL: https://example.com/
Title: Example Page
Links: 2
- https://example.com/docs
- https://example.com/about
```

抓取失败时，程序向标准错误输出错误信息并以非零状态码退出。

## 作为库使用

```python
from web_info_extractor import WebInfoExtractor

result = WebInfoExtractor().extract("https://example.com/")
print(result.title, result.link_count, result.links)
```

## 项目结构

- `src/web_info_extractor/models.py`：`ExtractionResult` 结果数据模型。
- `src/web_info_extractor/parsing.py`：纯 HTML 解析函数 `parse_html`。
- `src/web_info_extractor/extractor.py`：网页获取与提取类 `WebInfoExtractor`、`FetchError`。
- `src/web_info_extractor/cli.py`：结果格式化与命令行入口 `main`。
- `src/web_info_extractor/__init__.py`：公共 API 导出。
