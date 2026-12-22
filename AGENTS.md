# AGENTS.md

## 项目目标

`web-info-extractor` 是一个简单的 Python 网页信息提取工具。程序接收一个网页 URL，获取并解析 HTML，输出网页标题、有效超链接的绝对 URL 列表以及去重后的链接数量。

## 主要功能

- 使用 `requests` 发送 HTTP 请求，并为请求设置超时。
- 使用 `beautifulsoup4` 解析 HTML。
- 提取 `<title>` 文本；缺少标题时返回空字符串。
- 提取 `<a>` 标签中的有效 `href`，将相对地址转换为绝对 URL。
- 仅保留 HTTP 和 HTTPS 链接，按首次出现顺序去重。
- 正确处理没有有效链接的页面，并对 HTTP 请求失败提供合理的异常处理。
- 提供简单的命令行运行方式，输入 URL 后输出提取结果。

## 开发工具

- Python 3.11+
- `uv`：管理 Python 环境、运行时依赖、开发依赖和锁文件
- `requests`：获取网页 HTML
- `beautifulsoup4`：解析 HTML
- `pytest` 与 `pytest-cov`：自动化测试和覆盖率分析
- Ruff：代码检查和格式检查
- pre-commit：在 Git 提交前自动执行质量检查

## 代码组织

- `src/web_info_extractor/models.py`：定义 `ExtractionResult`，保存标题、链接列表和去重后的链接数量。
- `src/web_info_extractor/parsing.py`：实现纯 HTML 解析函数 `parse_html` 和链接规范化辅助函数 `_normalize_link`，不执行网络请求。
- `src/web_info_extractor/extractor.py`：实现网页获取与提取类 `WebInfoExtractor`、请求异常 `FetchError` 以及默认超时常量。
- `src/web_info_extractor/cli.py`：实现结果格式化函数 `format_result` 和命令行入口 `main`。
- `src/web_info_extractor/__init__.py`：导出软件包的公共 API。
- `tests/test_models.py`、`tests/test_parsing.py`、`tests/test_extractor.py`、`tests/test_cli.py`：按模块职责组织的自动化测试。
- `.pre-commit-config.yaml`：配置提交前执行的 Ruff Lint 和 Format 检查。
- `pyproject.toml` 和 `uv.lock`：保存项目依赖、Ruff 配置及锁定信息。
- 核心业务代码保持在约 100 行，原则上不超过 150 行，不计测试、配置、注释和空行。
- 不引入 GUI、Web 服务或复杂 CLI 框架。

## 编码规范

- 使用 Python 3.11 及以上版本，并为公共函数和类提供类型标注。
- 代码行宽不超过 88 个字符。
- HTTP 请求必须设置超时，不得无限等待。
- 处理请求异常时应保留清晰的失败上下文，不得静默忽略错误。
- 相对 URL 使用标准库 URL 工具转换为绝对 URL，只接受 HTTP 和 HTTPS 协议。
- 链接去重必须保留首次出现的顺序。
- 避免引入作业要求之外的运行时依赖。

## 测试与覆盖率要求

- 使用 `uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing` 运行全部测试并统计语句覆盖率和分支覆盖率。
- 自动化测试至少覆盖正常页面、缺少标题、没有有效链接、相对与重复链接、非法链接和 HTTP 请求失败等场景。
- 自行编写的业务代码语句覆盖率必须达到 100%，分支覆盖率必须达到至少 50%。
- 测试必须使用 Fake、Stub、Mock 或 pytest 机制模拟网络请求与响应，不得依赖真实网站。
- 断言必须验证功能结果或预期行为，不得编写只追求覆盖率数值的无效测试。
- 测试不得通过 `# pragma: no cover`、跳过测试或不合理的覆盖率排除配置提高覆盖率。

## 代码质量与提交前检查

- `pyproject.toml` 中设置 Ruff 行宽为 88，Lint 规则选择 `E4`、`E7`、`E9`、`F`。
- 执行 `uv run ruff check .` 进行静态代码检查。
- 执行 `uv run ruff format --check .` 进行格式检查。
- 执行 `uv run pre-commit install` 安装 Git Hook。
- 执行 `uv run pre-commit run --all-files` 运行全部提交前检查。
- pre-commit 在提交前自动运行 Ruff Lint 和 Format 检查，不得使用 `--no-verify` 绕过检查。

## Coding Agent 开发要求

- 开始修改前阅读本文件，并检查当前 Git 状态和已有改动。
- 保持修改聚焦于当前任务，不处理无关问题，不覆盖用户已有改动。
- 优先保持模块职责单一：HTML 解析、HTTP 获取、结果模型和命令行输出相互分离。
- 完成后运行测试覆盖率、Ruff Lint、Ruff Format 和 pre-commit 检查，只报告实际执行过的命令与结果。
- 不自行推送、创建 Pull Request 或执行其他 GitHub 写操作；仅在用户要求时提交 Git Commit。
- 项目结构、开发命令或质量要求发生变化时，同步更新本文件。
