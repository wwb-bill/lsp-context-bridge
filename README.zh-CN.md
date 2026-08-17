# 🔌 lsp-context-bridge

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**面向编码 agent 的 LSP 语义上下文。** 2026 编码 agent 缺口:agent 只能看到原始文件,缺少语义信息——类型、引用、定义位置、调用层级。本库构建 LSP 请求(hover / definition / references)并将响应解析为紧凑的 `SemanticContext` 供 agent 消费。含零依赖 JSON-RPC 帧封装。

配套 [code-ast-indexer](https://github.com/wwb-bill/code-ast-indexer)(静态 AST 结构)— 本库从语言服务器获取实时*语义*信息。零依赖。

```python
from lsp_context_bridge import Position, hover_request, parse_hover
pos = Position(line=10, character=5)
req = hover_request("src/main.py", pos)
text = parse_hover({"contents": {"value": "def main() -> None:"}})
```

```bash
pip install lsp-context-bridge
lsp-context-bridge request src/main.py 10 5 --method hover --json
lsp-context-bridge request src/main.py 10 5 --method references
lsp-context-bridge demo
```

MIT © [wwb-bill](https://github.com/wwb-bill)
