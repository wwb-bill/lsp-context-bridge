"""Core types for lsp-context-bridge."""

from __future__ import annotations

import time
from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class Position:
    """Zero-based LSP position."""

    line: int
    character: int

    def to_lsp(self) -> dict[str, int]:
        return {"line": self.line, "character": self.character}


@dataclass
class LspRequest:
    """A JSON-RPC request to an LSP server."""

    method: str
    params: dict[str, Any]
    request_id: int = 1

    def to_dict(self) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": self.request_id,
                "method": self.method, "params": self.params}


@dataclass
class SemanticContext:
    """Semantic context gathered for an agent: hover, references, definition."""

    file: str
    position: Position
    hover: str = ""
    definition: str = ""
    references: list[str] = field(default_factory=list)
    symbol: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @property
    def is_empty(self) -> bool:
        return not self.hover and not self.definition and not self.references
