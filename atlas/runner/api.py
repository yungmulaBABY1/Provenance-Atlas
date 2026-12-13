"""Build one Messages API request from a plan, send it, and read the streamed reply.

Only the standard library is used. The transport is injectable so the whole path
can be tested without a network or a key.
"""

from __future__ import annotations

import base64
from datetime import datetime, timezone
import json
import time
import urllib.error
import urllib.request

from ..contract import ContractError, canonical, sha256

RETRY_STATUSES = {429, 500, 502, 503, 504, 529}
TIMEOUT = 900
MEDIA = {"instrument": "text/plain", "run_prompt": "text/plain", "source_pdf": "application/pdf"}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def content_blocks(plan: dict, inputs: dict, *, redact: bool) -> list[dict]:
    """The user turn, in the plan's order. With redact=True, file bytes are replaced by their sha256."""
    blocks = []
    for key in plan["content_order"]:
        data, decl = inputs[key], plan["inputs"][key]
        if key == "run_prompt":
            text = data["bytes"].decode("utf-8")
            blocks.append({"type": "text", "text": f"<sha256:{data['sha256']}>" if redact else text})
        elif key == "source_pdf":
            payload = f"<sha256:{data['sha256']}>" if redact else base64.standard_b64encode(data["bytes"]).decode("ascii")
            blocks.append({"type": "document", "title": decl["title"],
                           "source": {"type": "base64", "media_type": "application/pdf", "data": payload}})
        else:
            payload = f"<sha256:{data['sha256']}>" if redact else data["bytes"].decode("utf-8")
            blocks.append({"type": "document", "title": decl["title"],
                           "source": {"type": "text", "media_type": "text/plain", "data": payload}})
    return blocks


def request_body(plan: dict, inputs: dict, *, redact: bool = False) -> dict:
    """The exact JSON body. No system prompt, no tools, streamed."""
    body = {"model": plan["model"], "max_tokens": plan["max_tokens"], "stream": True,
            "messages": [{"role": "user", "content": content_blocks(plan, inputs, redact=redact)}]}
    if plan.get("effort"):
        body["output_config"] = {"effort": plan["effort"]}
    return body


def urllib_transport(url: str, headers: dict, body: bytes, timeout: int):
    """(status, response headers, iterable of raw lines). Errors return their body as one chunk."""
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        response = urllib.request.urlopen(request, timeout=timeout)
    except urllib.error.HTTPError as exc:
        return exc.code, dict(exc.headers or {}), [exc.read() or b""]
    return response.status, dict(response.headers), iter(response.readline, b"")


def parse_stream(lines) -> dict:
    """Fold server-sent events into one message. Records every event type seen and any error event."""
    message, blocks, event, seen, error, stream_bytes = None, {}, None, [], None, 0
    for raw in lines:
        stream_bytes += len(raw)
        line = raw.decode("utf-8").rstrip("\r\n")
        if line.startswith("event:"):
            event = line[6:].strip()
            continue
        if not line.startswith("data:"):
            continue
        data = json.loads(line[5:].strip())
        kind = data.get("type", event)
        seen.append(kind)
        if kind == "message_start":
            message = data["message"]
        elif kind == "content_block_start":
            blocks[data["index"]] = {"type": data["content_block"]["type"], "text": "", "thinking": ""}
        elif kind == "content_block_delta":
            delta = data["delta"]
            block = blocks[data["index"]]
            if delta["type"] == "text_delta":
                block["text"] += delta["text"]
            elif delta["type"] == "thinking_delta":
                block["thinking"] += delta["thinking"]
        elif kind == "message_delta":
            message = {**(message or {}), "stop_reason": data["delta"].get("stop_reason"),
                       "stop_sequence": data["delta"].get("stop_sequence"),
                       "usage": {**((message or {}).get("usage") or {}), **(data.get("usage") or {})}}
        elif kind == "error":
            error = data.get("error", data)
    complete = "message_stop" in seen and error is None
    return {"message": message or {}, "blocks": [blocks[i] for i in sorted(blocks)], "event_types": seen,
            "error": error, "complete": complete, "stream_bytes": stream_bytes}


def send(url: str, headers: dict, body: bytes, *, transport=urllib_transport, clock=utc_now,
         sleep=time.sleep, max_attempts: int = 3, backoff: tuple[int, ...] = (10, 30)) -> tuple[list[dict], dict | None]:
    """Send once, retrying only when the API answered with a retryable status before any output.

    A failure after streaming started is recorded and not retried: a second
    generation would be a new run, which only the operator may decide.
    """
    attempts = []
    for number in range(1, max_attempts + 1):
        at = clock()
        try:
            status, response_headers, lines = transport(url, headers, body, TIMEOUT)
        except (urllib.error.URLError, OSError, TimeoutError) as exc:
            attempts.append({"attempt": number, "at": at, "outcome": "NETWORK_ERROR",
                             "detail": str(getattr(exc, "reason", exc))[:200]})
            return attempts, None
        request_id = response_headers.get("request-id") or response_headers.get("Request-Id")
        if status != 200:
            error_body = b"".join(lines)
            attempts.append({"attempt": number, "at": at, "outcome": "HTTP_ERROR", "status": status,
                             "request_id": request_id, "body_sha256": sha256(error_body),
                             "detail": error_body[:300].decode("utf-8", "replace")})
            if status in RETRY_STATUSES and number < max_attempts:
                sleep(backoff[min(number - 1, len(backoff) - 1)])
                continue
            return attempts, None
        parsed = parse_stream(lines)
        attempts.append({"attempt": number, "at": at, "finished_at": clock(), "outcome": "STREAMED",
                         "status": status, "request_id": request_id, "stream_bytes": parsed["stream_bytes"],
                         "stream_complete": parsed["complete"]})
        return attempts, parsed
    return attempts, None


def headers_for(plan: dict, api_key: str) -> dict:
    return {"x-api-key": api_key, "anthropic-version": plan["anthropic_version"],
            "content-type": "application/json", "accept": "text/event-stream"}


def recorded_headers(plan: dict) -> dict:
    """The headers as recorded: the key is replaced by a marker, never written."""
    return {**headers_for(plan, "<ANTHROPIC_API_KEY from environment; not recorded>")}


def body_bytes(body: dict) -> bytes:
    return canonical(body).encode("utf-8")


def check_no_secret(value, api_key: str) -> None:
    if api_key and api_key in canonical(value):
        raise ContractError("SECRET_IN_RECORD")
