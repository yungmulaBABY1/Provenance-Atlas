"""One plan-locked run: check inputs, send, write the private output and the receipt."""

from __future__ import annotations

from pathlib import Path
import platform

from ..contract import ContractError, canonical, sha256
from . import RECEIPT_SCHEMA, VERSION, api
from .plan import PROVIDERS, resolve_inputs

PACKAGE = Path(__file__).parent
STOP_STATUS = {"end_turn": "COMPLETE", "max_tokens": "TRUNCATED", "refusal": "REFUSED",
               "stop_sequence": "COMPLETE", "pause_turn": "INCOMPLETE"}


def outside(path: Path, root: Path) -> bool:
    return not path.resolve().is_relative_to(root.resolve())


def status_of(attempts: list[dict], parsed: dict | None) -> str:
    if parsed is None:
        return attempts[-1]["outcome"] if attempts else "NOT_SENT"
    if not parsed["complete"]:
        return "INCOMPLETE"
    return STOP_STATUS.get(parsed["message"].get("stop_reason"), "UNRECOGNIZED_STOP_REASON")


def execute(plan: dict, plan_bytes: bytes, root: Path, pdf_path: Path, out_dir: Path, api_key: str, *,
            allow_in_repo: bool = False, transport=api.urllib_transport, clock=api.utc_now,
            sleep=api.time.sleep) -> dict:
    """Run the plan once. Returns the receipt; writes output.md, thinking.txt (if any) and receipt.json."""
    if not api_key:
        raise ContractError("NO_API_KEY: set ANTHROPIC_API_KEY")
    if not allow_in_repo and not outside(out_dir, root):
        raise ContractError("OUTPUT_INSIDE_REPOSITORY: full outputs are private; choose a directory outside the repo")
    if out_dir.exists() and any(out_dir.iterdir()):
        raise ContractError(f"OUTPUT_DIR_NOT_EMPTY: {out_dir}")
    inputs = resolve_inputs(plan, root, pdf_path)
    body = api.request_body(plan, inputs)
    sent = api.body_bytes(body)
    redacted = api.request_body(plan, inputs, redact=True)
    attempts, parsed = api.send(PROVIDERS[plan["provider"]], api.headers_for(plan, api_key), sent,
                                transport=transport, clock=clock, sleep=sleep)

    texts = [b["text"] for b in (parsed or {}).get("blocks", []) if b["type"] == "text"]
    thinking = [b["thinking"] for b in (parsed or {}).get("blocks", []) if b["type"] == "thinking"]
    output = "\n\n".join(texts).encode("utf-8")
    thought = "\n\n".join(thinking).encode("utf-8")
    message = (parsed or {}).get("message", {})
    status = status_of(attempts, parsed)

    receipt = {
        "schema": RECEIPT_SCHEMA,
        "runner": {"name": "atlas.runner", "version": VERSION,
                   "code_sha256": {p.name: sha256(p.read_bytes()) for p in sorted(PACKAGE.glob("*.py"))}},
        "plan": {"id": plan["id"], "sha256": sha256(plan_bytes), "bytes": len(plan_bytes), "body": plan},
        "inputs": {key: {"sha256": inputs[key]["sha256"], "bytes": inputs[key]["size"],
                         **({"path": plan["inputs"][key]["path"]} if "path" in plan["inputs"][key] else {})}
                   for key in ("instrument", "run_prompt", "source_pdf")},
        "request": {"endpoint": PROVIDERS[plan["provider"]], "headers": api.recorded_headers(plan),
                    "body_sha256": sha256(sent), "body_bytes": len(sent),
                    "body_with_inputs_as_hashes": redacted,
                    "system_prompt": "NONE", "tools": [], "retrieval": "NONE"},
        "attempts": attempts,
        "response": {
            "message_id": message.get("id"),
            "model_reported": message.get("model"),
            "stop_reason": message.get("stop_reason"),
            "usage": message.get("usage"),
            "event_types": sorted(set((parsed or {}).get("event_types", []))),
            "stream_error": (parsed or {}).get("error"),
            "output": {"file": "output.md", "sha256": sha256(output), "bytes": len(output),
                       "text_blocks": len(texts), "retention": "PRIVATE"},
            "thinking": {"file": "thinking.txt" if thinking else None, "sha256": sha256(thought) if thinking else None,
                         "bytes": len(thought), "blocks": len(thinking), "retention": "PRIVATE"},
        },
        "status": status,
        "verification": {
            "request": "REQUEST_VERIFIED: the body sent is reconstructable from the plan and the pinned inputs",
            "model": "AS_REPORTED_BY_API_RESPONSE",
            "execution": "NOT_VERIFIED: provider-side execution is not observable",
            "independence": "NOT_ESTABLISHED: pretraining exposure to the source is not controlled",
        },
        "environment": {"implementation": platform.python_implementation(), "python": platform.python_version()},
    }
    api.check_no_secret(receipt, api_key)
    out_dir.mkdir(parents=True, exist_ok=True)
    if parsed is not None:
        (out_dir / "output.md").write_bytes(output)
        if thinking:
            (out_dir / "thinking.txt").write_bytes(thought)
    (out_dir / "receipt.json").write_text(canonical(receipt) + "\n", encoding="utf-8")
    return receipt


def verify(receipt: dict, out_dir: Path) -> dict:
    """Recheck the private files against the receipt's hashes."""
    result = {}
    for key in ("output", "thinking"):
        entry = receipt["response"][key]
        if not entry.get("file"):
            continue
        data = (out_dir / entry["file"]).read_bytes()
        result[key] = "MATCH" if sha256(data) == entry["sha256"] and len(data) == entry["bytes"] else "MISMATCH"
    return result
