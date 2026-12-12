"""atlas.runner: plan-locked stage-1 runs. No network: the transport is a fake."""

from __future__ import annotations

import base64
import json
from pathlib import Path
import tempfile
import unittest

from atlas.contract import ContractError, canonical, sha256
from atlas.runner import api, plan as planmod
from atlas.runner.__main__ import main
from atlas.runner.run import execute, verify

ROOT = Path(__file__).resolve().parents[2]
KEY = "sk-ant-test-0000-secret"
PDF = b"%PDF-1.4\n% fake source for tests\n"


def sse(*events: dict) -> list[bytes]:
    lines = []
    for event in events:
        lines += [f"event: {event['type']}\n".encode(), f"data: {json.dumps(event)}\n".encode(), b"\n"]
    return lines


def stream(text: str = "## 1. WHAT WAS LITERALLY MEASURED\nok", stop: str = "end_turn", thinking: str = "",
           model: str = "claude-opus-5-5-20260922", error: dict | None = None) -> list[bytes]:
    events = [{"type": "message_start", "message": {"id": "msg_01", "model": model, "usage": {"input_tokens": 10}}}]
    index = 0
    if thinking:
        events += [{"type": "content_block_start", "index": 0, "content_block": {"type": "thinking", "thinking": ""}},
                   {"type": "content_block_delta", "index": 0, "delta": {"type": "thinking_delta", "thinking": thinking}},
                   {"type": "content_block_stop", "index": 0}]
        index = 1
    events += [{"type": "content_block_start", "index": index, "content_block": {"type": "text", "text": ""}},
               {"type": "content_block_delta", "index": index, "delta": {"type": "text_delta", "text": text[:5]}},
               {"type": "content_block_delta", "index": index, "delta": {"type": "text_delta", "text": text[5:]}}]
    if error:
        return sse(*events, {"type": "error", "error": error})
    events += [{"type": "content_block_stop", "index": index},
               {"type": "message_delta", "delta": {"stop_reason": stop, "stop_sequence": None},
                "usage": {"output_tokens": 42}},
               {"type": "message_stop"}]
    return sse(*events)


class Transport:
    def __init__(self, *replies):
        self.replies, self.calls = list(replies), []

    def __call__(self, url, headers, body, timeout):
        self.calls.append({"url": url, "headers": headers, "body": json.loads(body)})
        status, lines = self.replies.pop(0)
        return status, {"request-id": f"req_{len(self.calls)}"}, lines


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.root = base / "repo"
        (self.root / "prompts").mkdir(parents=True)
        (self.root / "prompts" / "instrument.txt").write_text("INSTRUMENT TEXT\n", encoding="utf-8")
        (self.root / "prompts" / "run-prompt.txt").write_text("RUN PROMPT\n", encoding="utf-8")
        self.pdf = base / "private" / "source.pdf"
        self.pdf.parent.mkdir()
        self.pdf.write_bytes(PDF)
        self.out = base / "private" / "run-1"
        self.plan = {
            "schema": "atlas-run-plan/0.1", "id": "urn:atlas:runplan:test:1", "stage": "claim-extraction",
            "provider": "anthropic", "model": "claude-opus-5-5", "anthropic_version": "2023-06-01",
            "max_tokens": 64000, "effort": "medium", "tools": [],
            "inputs": {
                "instrument": {"path": "prompts/instrument.txt", "sha256": sha256(b"INSTRUMENT TEXT\n"),
                               "title": "1-claim-extraction.txt"},
                "run_prompt": {"path": "prompts/run-prompt.txt", "sha256": sha256(b"RUN PROMPT\n"),
                               "title": "run prompt"},
                "source_pdf": {"sha256": sha256(PDF), "bytes": len(PDF), "title": "source.pdf"}},
            "content_order": ["instrument", "source_pdf", "run_prompt"],
            "declared_at": "2026-12-12T00:00:00Z", "declared_by": "test"}
        self.plan_bytes = canonical(self.plan).encode()

    def tearDown(self):
        self.tmp.cleanup()

    def run_plan(self, transport, **kw):
        return execute(self.plan, self.plan_bytes, self.root, self.pdf, self.out, KEY, transport=transport,
                       clock=lambda: "2026-12-12T00:00:00Z", sleep=lambda s: None, **kw)


class PlanChecks(Fixture):
    def test_valid_plan(self):
        self.assertIs(planmod.validate(self.plan), self.plan)

    def test_tools_must_be_empty(self):
        self.plan["tools"] = [{"type": "web_search"}]
        with self.assertRaisesRegex(ContractError, "tools"):
            planmod.validate(self.plan)

    def test_run_prompt_must_be_last(self):
        self.plan["content_order"] = ["run_prompt", "instrument", "source_pdf"]
        with self.assertRaisesRegex(ContractError, "content_order"):
            planmod.validate(self.plan)

    def test_max_tokens_bounded(self):
        self.plan["max_tokens"] = 200000
        with self.assertRaisesRegex(ContractError, "max_tokens"):
            planmod.validate(self.plan)

    def test_input_hash_mismatch_refuses_before_sending(self):
        self.pdf.write_bytes(PDF + b"x")
        transport = Transport()
        with self.assertRaisesRegex(ContractError, "source_pdf"):
            self.run_plan(transport)
        self.assertEqual(transport.calls, [])
        self.assertFalse(self.out.exists())

    def test_output_inside_repository_refused(self):
        self.out = self.root / "private-run"
        with self.assertRaisesRegex(ContractError, "OUTPUT_INSIDE_REPOSITORY"):
            self.run_plan(Transport())

    def test_no_key_refused(self):
        with self.assertRaisesRegex(ContractError, "NO_API_KEY"):
            execute(self.plan, self.plan_bytes, self.root, self.pdf, self.out, "", transport=Transport())


class Runs(Fixture):
    def test_complete_run(self):
        transport = Transport((200, stream(thinking="private reasoning")))
        receipt = self.run_plan(transport)
        self.assertEqual(receipt["status"], "COMPLETE")
        self.assertEqual(receipt["response"]["model_reported"], "claude-opus-5-5-20260922")
        self.assertEqual((self.out / "output.md").read_text(), "## 1. WHAT WAS LITERALLY MEASURED\nok")
        self.assertEqual((self.out / "thinking.txt").read_text(), "private reasoning")
        self.assertEqual(receipt["response"]["output"]["sha256"],
                         sha256(b"## 1. WHAT WAS LITERALLY MEASURED\nok"))
        self.assertEqual(verify(receipt, self.out), {"output": "MATCH", "thinking": "MATCH"})

    def test_request_is_exactly_the_plan(self):
        transport = Transport((200, stream()))
        receipt = self.run_plan(transport)
        sent = transport.calls[0]["body"]
        self.assertEqual(sent["model"], "claude-opus-5-5")
        self.assertEqual(sent["max_tokens"], 64000)
        self.assertEqual(sent["output_config"], {"effort": "medium"})
        self.assertNotIn("system", sent)
        self.assertNotIn("tools", sent)
        blocks = sent["messages"][0]["content"]
        self.assertEqual([b["type"] for b in blocks], ["document", "document", "text"])
        self.assertEqual(blocks[0]["source"], {"type": "text", "media_type": "text/plain", "data": "INSTRUMENT TEXT\n"})
        self.assertEqual(base64.b64decode(blocks[1]["source"]["data"]), PDF)
        self.assertEqual(blocks[2]["text"], "RUN PROMPT\n")
        self.assertEqual(receipt["request"]["body_sha256"], sha256(canonical(sent).encode()))
        redacted = receipt["request"]["body_with_inputs_as_hashes"]["messages"][0]["content"]
        self.assertEqual(redacted[1]["source"]["data"], f"<sha256:{sha256(PDF)}>")

    def test_key_never_recorded(self):
        transport = Transport((200, stream()))
        self.run_plan(transport)
        self.assertEqual(transport.calls[0]["headers"]["x-api-key"], KEY)
        self.assertNotIn(KEY, (self.out / "receipt.json").read_text())

    def test_key_echo_in_error_is_refused(self):
        with self.assertRaisesRegex(ContractError, "SECRET_IN_RECORD"):
            self.run_plan(Transport((400, [f'{{"error":"bad key {KEY}"}}'.encode()])))

    def test_truncated(self):
        receipt = self.run_plan(Transport((200, stream(stop="max_tokens"))))
        self.assertEqual(receipt["status"], "TRUNCATED")

    def test_refusal(self):
        self.assertEqual(self.run_plan(Transport((200, stream(stop="refusal"))))["status"], "REFUSED")

    def test_retry_only_before_output(self):
        transport = Transport((529, [b'{"type":"error","error":{"type":"overloaded_error"}}']), (200, stream()))
        receipt = self.run_plan(transport)
        self.assertEqual(receipt["status"], "COMPLETE")
        self.assertEqual([a["outcome"] for a in receipt["attempts"]], ["HTTP_ERROR", "STREAMED"])

    def test_stream_error_not_retried(self):
        transport = Transport((200, stream(error={"type": "overloaded_error", "message": "x"})), (200, stream()))
        receipt = self.run_plan(transport)
        self.assertEqual(receipt["status"], "INCOMPLETE")
        self.assertEqual(len(transport.calls), 1)
        self.assertEqual(receipt["response"]["stream_error"]["type"], "overloaded_error")

    def test_client_error_not_retried(self):
        transport = Transport((400, [b'{"type":"error"}']), (200, stream()))
        receipt = self.run_plan(transport)
        self.assertEqual(receipt["status"], "HTTP_ERROR")
        self.assertEqual(len(transport.calls), 1)
        self.assertFalse((self.out / "output.md").exists())
        self.assertTrue((self.out / "receipt.json").exists())

    def test_output_dir_must_be_empty(self):
        self.out.mkdir(parents=True)
        (self.out / "old.txt").write_text("x")
        with self.assertRaisesRegex(ContractError, "OUTPUT_DIR_NOT_EMPTY"):
            self.run_plan(Transport((200, stream())))

    def test_verify_detects_edit(self):
        receipt = self.run_plan(Transport((200, stream())))
        (self.out / "output.md").write_text("edited")
        self.assertEqual(verify(receipt, self.out), {"output": "MISMATCH"})


class CommittedPlans(unittest.TestCase):
    def test_every_committed_plan_checks(self):
        plans = sorted((ROOT / "tests/atlas/runner/plans").glob("*.json"))
        self.assertTrue(plans)
        for path in plans:
            with self.subTest(plan=path.name):
                self.assertEqual(main(["check", str(path), "--root", str(ROOT)]), 0)


if __name__ == "__main__":
    unittest.main()
