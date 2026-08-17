"""Tests for LSP JSON-RPC framing."""

import json

from lsp_context_bridge import encode_message, decode_stream, parse_response


class TestFraming:
    def test_encode_has_content_length(self):
        payload = {"jsonrpc": "2.0", "id": 1, "method": "test"}
        data = encode_message(payload)
        assert data.startswith(b"Content-Length: ")
        assert b"\r\n\r\n" in data

    def test_roundtrip(self):
        payload = {"jsonrpc": "2.0", "id": 1, "method": "test", "params": {"a": 1}}
        data = encode_message(payload)
        msg, rest = decode_stream(data)
        assert msg == payload
        assert rest == b""

    def test_unicode_body(self):
        payload = {"jsonrpc": "2.0", "method": "hover", "params": {"text": "中文"}}
        data = encode_message(payload)
        msg, _ = decode_stream(data)
        assert msg["params"]["text"] == "中文"

    def test_incomplete_buffer(self):
        payload = {"jsonrpc": "2.0", "id": 1, "method": "test"}
        data = encode_message(payload)
        msg, rest = decode_stream(data[:10])  # partial header
        assert msg is None
        assert rest == data[:10]

    def test_multiple_messages(self):
        p1 = {"jsonrpc": "2.0", "id": 1, "method": "a"}
        p2 = {"jsonrpc": "2.0", "id": 2, "method": "b"}
        stream = encode_message(p1) + encode_message(p2)
        msg1, rest = decode_stream(stream)
        msg2, rest2 = decode_stream(rest)
        assert msg1["method"] == "a"
        assert msg2["method"] == "b"
        assert rest2 == b""


class TestParseResponse:
    def test_result(self):
        assert parse_response({"jsonrpc": "2.0", "id": 1, "result": {"x": 1}}) == {"x": 1}

    def test_error_raises(self):
        import pytest
        with pytest.raises(ValueError, match="LSP error"):
            parse_response({"jsonrpc": "2.0", "id": 1, "error": {"code": -1, "message": "boom"}})

    def test_no_result(self):
        assert parse_response({"jsonrpc": "2.0", "id": 1}) is None
