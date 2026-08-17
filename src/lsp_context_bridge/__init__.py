"""lsp-context-bridge — LSP semantic context for coding agents.

2026 coding-agent gap: agents see raw files but lack semantic information —
types, references, call hierarchy, definition sites. This library builds the
LSP requests (hover / definition / references) and parses the responses into
a compact SemanticContext an agent can consume. Zero-dependency JSON-RPC
framing included.

Usage:
    from lsp_context_bridge import Position, hover_request, parse_hover

    pos = Position(line=10, character=5)
    req = hover_request("src/main.py", pos)
    # send req.to_dict() to an LSP server; parse result:
    text = parse_hover({"contents": {"value": "def main() -> None:"}})
"""

from .types import Position, LspRequest, SemanticContext
from .jsonrpc import encode_message, decode_stream, parse_response
from .bridge import (hover_request, definition_request, references_request,
                     parse_hover, parse_definition, parse_references, build_context)

__version__ = "0.1.0"

__all__ = [
    "Position",
    "LspRequest",
    "SemanticContext",
    "encode_message",
    "decode_stream",
    "parse_response",
    "hover_request",
    "definition_request",
    "references_request",
    "parse_hover",
    "parse_definition",
    "parse_references",
    "build_context",
]
