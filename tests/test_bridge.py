"""Tests for LSP request builders and response parsers."""

from lsp_context_bridge import (
    Position, hover_request, definition_request, references_request,
    parse_hover, parse_definition, parse_references, build_context,
    SemanticContext,
)


class TestRequests:
    def test_hover_request(self):
        r = hover_request("src/main.py", Position(10, 5), rid=7)
        assert r.method == "textDocument/hover"
        assert r.request_id == 7
        assert r.params["position"] == {"line": 10, "character": 5}
        assert "file://src/main.py" in r.params["textDocument"]["uri"]

    def test_definition_request(self):
        r = definition_request("src/main.py", Position(3, 0))
        assert r.method == "textDocument/definition"

    def test_references_request(self):
        r = references_request("src/main.py", Position(3, 0), include_declaration=True)
        assert r.method == "textDocument/references"
        assert r.params["context"]["includeDeclaration"] is True

    def test_position_to_lsp(self):
        assert Position(1, 2).to_lsp() == {"line": 1, "character": 2}

    def test_request_to_dict(self):
        r = hover_request("f.py", Position(0, 0))
        d = r.to_dict()
        assert d["jsonrpc"] == "2.0"
        assert d["method"] == "textDocument/hover"


class TestParseHover:
    def test_string_contents(self):
        assert parse_hover({"contents": "plain"}) == "plain"

    def test_dict_contents(self):
        assert parse_hover({"contents": {"value": "def main() -> None:"}}) == "def main() -> None:"

    def test_list_contents(self):
        result = {"contents": ["a", {"value": "b"}]}
        assert parse_hover(result) == "a\nb"

    def test_empty(self):
        assert parse_hover(None) == ""
        assert parse_hover({}) == ""


class TestParseDefinition:
    def test_single(self):
        result = {"uri": "file:///src/main.py", "range": {"start": {"line": 42, "character": 0}}}
        assert "42" in parse_definition(result)

    def test_list(self):
        result = [{"uri": "file:///a.py", "range": {"start": {"line": 1, "character": 0}}}]
        assert "a.py:1" in parse_definition(result)

    def test_empty(self):
        assert parse_definition(None) == ""


class TestParseReferences:
    def test_locations(self):
        result = [
            {"uri": "file:///a.py", "range": {"start": {"line": 1, "character": 0}}},
            {"uri": "file:///b.py", "range": {"start": {"line": 2, "character": 3}}},
        ]
        refs = parse_references(result)
        assert len(refs) == 2
        assert "b.py:2" in refs[1]

    def test_empty(self):
        assert parse_references(None) == []
        assert parse_references([]) == []


class TestBuildContext:
    def test_full(self):
        ctx = build_context(
            "src/main.py", Position(10, 5), "main",
            {"contents": {"value": "def main() -> None:"}},
            {"uri": "file:///src/main.py", "range": {"start": {"line": 10, "character": 0}}},
            [{"uri": "file:///src/other.py", "range": {"start": {"line": 3, "character": 0}}}],
        )
        assert isinstance(ctx, SemanticContext)
        assert ctx.symbol == "main"
        assert "def main" in ctx.hover
        assert ctx.references

    def test_empty_detection(self):
        ctx = SemanticContext(file="f", position=Position(0, 0))
        assert ctx.is_empty is True

    def test_to_dict(self):
        ctx = build_context("f.py", Position(1, 1), "x", None, None, None)
        d = ctx.to_dict()
        assert d["symbol"] == "x"
        assert d["references"] == []
