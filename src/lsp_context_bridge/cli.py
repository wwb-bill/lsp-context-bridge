"""CLI for lsp-context-bridge."""

from __future__ import annotations

import json
import sys

from .types import Position
from .bridge import (hover_request, definition_request, references_request,
                     parse_hover, parse_definition, parse_references)


def _utf8_stdout() -> None:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def main(argv: list[str] | None = None) -> None:
    args = list(argv) if argv is not None else sys.argv[1:]
    if not args or args[0] in ("--help", "-h"):
        print("lsp-context-bridge — LSP semantic context for coding agents")
        print("\nUsage:")
        print("  lsp-context-bridge request <file> <line> <col> --method hover|definition|references [--json]")
        print("  lsp-context-bridge demo")
        sys.exit(0)

    if args[0] == "request" and len(args) >= 4:
        file, line, col = args[1], int(args[2]), int(args[3])
        method = "hover"
        json_out = "--json" in args
        for i, a in enumerate(args):
            if a == "--method" and i + 1 < len(args):
                method = args[i + 1]
        pos = Position(line=line, character=col)
        req = {
            "hover": hover_request, "definition": definition_request,
            "references": references_request,
        }.get(method, hover_request)(file, pos)
        if json_out:
            print(json.dumps(req.to_dict(), indent=2))
        else:
            print(f"{req.method} {file}@{line}:{col} (id={req.request_id})")
        sys.exit(0)

    if args[0] == "demo":
        pos = Position(line=10, character=5)
        hover = hover_request("src/main.py", pos, rid=1)
        refs = references_request("src/main.py", pos, rid=2)
        print(f"hover: {hover.method} params keys={sorted(hover.params.keys())}")
        print(f"refs:  {refs.method} context.includeDeclaration={refs.params['context']['includeDeclaration']}")
        sample = parse_hover({"contents": {"value": "def main() -> None:  # demo"}})
        print(f"parsed hover: {sample}")
        sys.exit(0)

    print(f"Unknown: {args[0]}", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    _utf8_stdout()
    main()
