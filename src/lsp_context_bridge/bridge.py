"""LspBridge — build LSP semantic-context queries and parse responses."""

from __future__ import annotations

from .types import LspRequest, Position, SemanticContext
from .jsonrpc import parse_response


def hover_request(file: str, pos: Position, rid: int = 1) -> LspRequest:
    return LspRequest("textDocument/hover", {
        "textDocument": {"uri": f"file://{file}"},
        "position": pos.to_lsp(),
    }, request_id=rid)


def definition_request(file: str, pos: Position, rid: int = 1) -> LspRequest:
    return LspRequest("textDocument/definition", {
        "textDocument": {"uri": f"file://{file}"},
        "position": pos.to_lsp(),
    }, request_id=rid)


def references_request(file: str, pos: Position, rid: int = 1,
                       include_declaration: bool = False) -> LspRequest:
    return LspRequest("textDocument/references", {
        "textDocument": {"uri": f"file://{file}"},
        "position": pos.to_lsp(),
        "context": {"includeDeclaration": include_declaration},
    }, request_id=rid)


def parse_hover(result: dict | None) -> str:
    """Extract hover text from an LSP hover result."""
    if not result or "contents" not in result:
        return ""
    contents = result["contents"]
    if isinstance(contents, str):
        return contents
    if isinstance(contents, dict):
        return contents.get("value", "")
    if isinstance(contents, list):
        parts = []
        for c in contents:
            if isinstance(c, str):
                parts.append(c)
            elif isinstance(c, dict):
                parts.append(c.get("value", ""))
        return "\n".join(p for p in parts if p)
    return ""


def parse_definition(result: dict | None) -> str:
    """Extract a readable definition location."""
    if not result:
        return ""
    locations = result if isinstance(result, list) else [result]
    for loc in locations:
        uri = loc.get("uri", "")
        rng = loc.get("range", {})
        start = rng.get("start", {})
        return f"{uri}:{start.get('line', 0)}:{start.get('character', 0)}"
    return ""


def parse_references(result: list | None) -> list[str]:
    """Extract reference locations."""
    if not result:
        return []
    out = []
    for loc in result:
        uri = loc.get("uri", "")
        start = loc.get("range", {}).get("start", {})
        out.append(f"{uri}:{start.get('line', 0)}:{start.get('character', 0)}")
    return out[:20]


def build_context(file: str, pos: Position, symbol: str,
                  hover: dict | None, definition: dict | None,
                  references: list | None) -> SemanticContext:
    """Assemble a SemanticContext from LSP responses."""
    return SemanticContext(
        file=file,
        position=pos,
        symbol=symbol,
        hover=parse_hover(hover),
        definition=parse_definition(definition),
        references=parse_references(references),
    )
