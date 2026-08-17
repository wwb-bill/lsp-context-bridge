# 🔌 lsp-context-bridge

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![CI](https://github.com/wwb-bill/lsp-context-bridge/actions/workflows/ci.yml/badge.svg)](https://github.com/wwb-bill/lsp-context-bridge/actions/workflows/ci.yml)
[![No Dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen)](#)

**LSP semantic context for coding agents.** 2026 coding-agent gap: agents see raw files but lack semantic information — types, references, definition sites, call hierarchy. This library builds the LSP requests (hover / definition / references) and parses the responses into a compact `SemanticContext` an agent can consume. Zero-dependency JSON-RPC framing included.

Complements [code-ast-indexer](https://github.com/wwb-bill/code-ast-indexer) (static AST structure) — this adds live *semantic* information from a language server.

> Zero dependencies. Pure Python stdlib.

## Quick Start

```bash
pip install lsp-context-bridge
```

## Usage

```python
from lsp_context_bridge import Position, hover_request, parse_hover

pos = Position(line=10, character=5)
req = hover_request("src/main.py", pos)
# send req.to_dict() to an LSP server over stdio:
text = parse_hover({"contents": {"value": "def main() -> None:"}})
```

## CLI

```bash
lsp-context-bridge request src/main.py 10 5 --method hover --json
lsp-context-bridge request src/main.py 10 5 --method references
lsp-context-bridge demo
```

## Building blocks

| Module | Purpose |
|--------|---------|
| `jsonrpc.py` | Content-Length framing encode/decode, response parsing |
| `bridge.py` | hover/definition/references request builders + parsers |
| `types.py` | Position, LspRequest, SemanticContext |

## License

MIT © [wwb-bill](https://github.com/wwb-bill)
