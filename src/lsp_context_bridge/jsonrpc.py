"""LSP JSON-RPC framing — Content-Length header + JSON body (zero-dep stdlib)."""

from __future__ import annotations

import json
from typing import Any


def encode_message(payload: dict[str, Any]) -> bytes:
    """Encode a JSON-RPC message with LSP Content-Length framing."""
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    header = f"Content-Length: {len(body)}\r\n\r\n".encode("ascii")
    return header + body


def decode_stream(data: bytes) -> tuple[dict[str, Any] | None, bytes]:
    """Decode the first LSP message from a byte buffer.

    Returns (message, remaining_bytes). Returns (None, data) when a
    complete message isn't available yet.
    """
    header_end = data.find(b"\r\n\r\n")
    if header_end == -1:
        return None, data
    headers = data[:header_end].decode("ascii", errors="replace")
    length = 0
    for line in headers.split("\r\n"):
        if line.lower().startswith("content-length:"):
            length = int(line.split(":", 1)[1].strip())
    body_start = header_end + 4
    if len(data) < body_start + length:
        return None, data
    body = data[body_start:body_start + length]
    try:
        message = json.loads(body.decode("utf-8"))
    except json.JSONDecodeError:
        message = None
    return message, data[body_start + length:]


def parse_response(message: dict[str, Any]) -> dict[str, Any] | None:
    """Extract the result from a JSON-RPC response."""
    if "error" in message:
        raise ValueError(f"LSP error: {message['error']}")
    return message.get("result")
