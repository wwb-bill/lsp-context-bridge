"""Tests for CLI."""

import json

import pytest

from lsp_context_bridge.cli import main


class TestCLI:
    def test_request_json(self, capsys):
        with pytest.raises(SystemExit):
            main(["request", "src/main.py", "10", "5", "--method", "hover", "--json"])
        d = json.loads(capsys.readouterr().out)
        assert d["method"] == "textDocument/hover"
        assert d["params"]["position"] == {"line": 10, "character": 5}

    def test_request_text(self, capsys):
        with pytest.raises(SystemExit):
            main(["request", "src/main.py", "3", "0", "--method", "references"])
        out = capsys.readouterr().out
        assert "textDocument/references" in out

    def test_demo(self, capsys):
        with pytest.raises(SystemExit):
            main(["demo"])
        out = capsys.readouterr().out
        assert "hover:" in out
        assert "parsed hover" in out
