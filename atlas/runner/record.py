"""Draft the repository record of a checked API run: context.json plus the two public files.

Input: a run directory whose receipt is COMPLETE and whose private check PASSed, the source PDF,
and the source packet (SOURCES.json) that already pins the PDF. Output, in the repository:

  <dir>/context.json              drafted from the plan, receipt and check; fields that need a
                                  recorder's judgment are marked DRAFT_RECORDER_TO_COMPLETE
  <dir>/anchor-verification.json  the extraction local stage, unchanged, against the real packet
  <dir>/output-redacted.md

The draft is then built in memory (atlas.extraction.build, unchanged) to prove it builds. No
receipt is written: a recorder completes the DRAFT fields, runs `record-check`, then
`python -m atlas.extraction build`. Nothing here judges any claim.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from ..contract import ContractError, load_json, read_artifact, sha256
from ..extraction import local
from ..extraction.__main__ import check_local_gate, check_source_overlap
from ..extraction.build import CONTEXT_SCHEMA, build

DRAFT = "DRAFT_RECORDER_TO_COMPLETE"


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def find_drafts(value, path="context") -> list[str]:
    if isinstance(value, dict):
        return [p for k, v in value.items() for p in find_drafts(v, f"{path}.{k}")]
    if isinstance(value, list):
        return [p for i, v in enumerate(value) for p in find_drafts(v, f"{path}[{i}]")]
    return [path] if isinstance(value, str) and DRAFT in value else []


def draft_context(root: Path, run_dir: Path, pdf_path: Path, *, dir_rel: str, run_id: str, work_id: str,
                  sources_json: str, source_id: str, operator: str, recorded_by: str) -> dict:
    receipt_bytes = (run_dir / "receipt.json").read_bytes()
    receipt = load_json(receipt_bytes)
    if receipt["status"] != "COMPLETE":
        raise ContractError(f"RUN_NOT_COMPLETE: {receipt['status']}")
    check = load_json((run_dir / "check.json").read_bytes()) if (run_dir / "check.json").exists() else None
    if not check or check["status"] != "PASS":
        raise ContractError("RUN_NOT_CHECKED: run `python -m atlas.runner check-output` first; it must PASS")
    if check["receipt_sha256"] != sha256(receipt_bytes):
        raise ContractError("CHECK_IS_FOR_ANOTHER_RECEIPT")
    full, pdf = (run_dir / "output.md").read_bytes(), pdf_path.read_bytes()
    if sha256(full) != receipt["response"]["output"]["sha256"]:
        raise ContractError("OUTPUT_HASH_MISMATCH: output.md differs from the receipt")
    if sha256(pdf) != receipt["inputs"]["source_pdf"]["sha256"]:
        raise ContractError("SOURCE_PDF_HASH_MISMATCH: not the PDF this run was sent")

    sources_path = root / sources_json
    packet_bytes = sources_path.read_bytes()
    entry = load_json(packet_bytes)["sources"].get(source_id)
    if entry is None:
        raise ContractError(f"SOURCE_NOT_IN_PACKET: {source_id}")
    if entry.get("retrieval", {}).get("sha256") != sha256(pdf):
        raise ContractError("SOURCE_PDF_NOT_PINNED_BY_PACKET: the packet's retrieval sha256 differs from this PDF")

    target = root / dir_rel
    if not target.resolve().is_relative_to(root.resolve()):
        raise ContractError("RECORD_DIR_OUTSIDE_REPOSITORY")
    if target.exists() and any(target.iterdir()):
        raise ContractError(f"RECORD_DIR_NOT_EMPTY: {dir_rel}")

    plan = receipt["plan"]["body"]
    method = {}
    for key in ("instrument", "run_prompt"):
        pin = plan["inputs"][key]
        data = read_artifact(root, {"path": pin["path"], "sha256": pin["sha256"]})
        method[key] = {"path": pin["path"], "sha256": pin["sha256"],
                       **({"git_blob_sha1": git_blob_sha1(data)} if key == "instrument" else {})}
    last = receipt["attempts"][-1]
    av_path, red_path = f"{dir_rel}/anchor-verification.json", f"{dir_rel}/output-redacted.md"
    context = {
        "schema_version": CONTEXT_SCHEMA,
        "run": {
            "id": run_id,
            "method": {
                "name": f"claim-extraction (Provenance instrument) under {plan['inputs']['run_prompt']['title']}",
                **method,
                "departures_from_instrument": [
                    "No retrieval: tools [] in the request (REQUEST_VERIFIED).",
                    *plan.get("departures_from_chat_run", []),
                    f"{DRAFT}: add any departure visible in the output (e.g. sections added after the required output).",
                ],
                "scope": "Claim map of one paper (Stage 1 of the Provenance sequence). Not an audit: no prosecutor, "
                         "counter-audit or citation-network stage was run.",
            },
            "runner": {"identity": receipt["response"]["model_reported"],
                       "interface": f"Anthropic Messages API via atlas.runner {receipt['runner']['version']}",
                       "basis": "API_RESPONSE: model field of the streamed response",
                       "verification": "NOT_ESTABLISHED"},
            "conditions": {
                "chat": "NOT_APPLICABLE: one API request; no chat, memory, connectors or system prompt (REQUEST_VERIFIED)",
                "attachments": (f"REQUEST_VERIFIED: request body sha256 {receipt['request']['body_sha256']} is "
                                f"reconstructable from plan {plan['id']} (sha256 {receipt['plan']['sha256']}): "
                                f"{', '.join(plan['content_order'])}, in that order"),
                "attempt": (f"RUNNER_RECORDED: {len(receipt['attempts'])} attempt(s); status {receipt['status']}, "
                            f"stop_reason {receipt['response']['stop_reason']}; no retry after output began"),
                "web_search": "NOT_AVAILABLE: tools [] in the request (REQUEST_VERIFIED)",
                "code_tool": "NOT_AVAILABLE: tools [] in the request (REQUEST_VERIFIED)",
                "model_settings": (f"model {plan['model']}, max_tokens {plan['max_tokens']}, effort {plan['effort']} "
                                   "(REQUEST_VERIFIED)"),
            },
            "executed_at": {"kind": "bounded", "value": f"{last['at']}/{last['finished_at']}",
                            "basis": "RUNNER_RECORDED: atlas.runner clock at request start and stream end"},
            "exposure": {"run_context": "One API request carrying only the plan's three inputs (REQUEST_VERIFIED)",
                         "self_reported": f"{DRAFT}: quote the run's own statement on prior exposure, or 'none stated'",
                         "independence": "NOT_ESTABLISHED"},
            "operator": operator,
            "recorded_by": recorded_by,
            "prior_attempts": [],
        },
        "source": {
            "work_id": work_id,
            "packet_source_id": source_id,
            "sources_json": {"path": sources_json, "sha256": sha256(packet_bytes)},
            "pdf": {"sha256": sha256(pdf), "bytes": len(pdf),
                    "basis": f"Pinned by the run plan and by {sources_json} ({source_id}). Not redistributed."},
            "extraction": {k: check["extraction"][k] for k in ("tool", "command", "output_sha256", "output_characters")},
        },
        "output": {"full_sha256": sha256(full), "full_bytes": len(full),
                   "received_as": (f"RUNNER_WRITTEN: output.md written by atlas.runner from the API stream; "
                                   f"run receipt sha256 {sha256(receipt_bytes)}"),
                   "retention": "PRIVATE: the full output, thinking and run receipt are not committed (source-light)."},
        "local": {"full_output_sha256": sha256(full), "pdf_sha256": sha256(pdf), "evidence_anchor_ids": [],
                  "excerpt_dir": dir_rel, "public_paths": {"anchor_verification": av_path, "redacted_output": red_path}},
        "public": {"anchor_verification": {"path": av_path, "sha256": None},
                   "redacted_output": {"path": red_path, "sha256": None}, "evidence_excerpts": []},
        "links": {"import_bundle": {"status": "NOT_LINKED", "reason": f"{DRAFT}: state why no reviewed import is linked"},
                  "provisional_map_bundle": {"status": "NOT_APPLICABLE",
                                             "reason": f"{DRAFT}: state why no provisional map applies"}},
        "evidence_check": {"status": "NOT_RUN", "reason": f"{DRAFT}: state why the evidence check was not run"},
    }

    # The extraction local stage against the real packet, with the CLI's gates, then written.
    produced = local.produce(context, root, full, pdf)
    check_local_gate(full, produced)
    overlap = check_source_overlap(context, root, full, pdf, produced)
    created = not target.exists()
    target.mkdir(parents=True, exist_ok=True)
    try:
        local.write(context, root, full, pdf)
        context["public"]["anchor_verification"]["sha256"] = sha256(produced["anchor_verification"])
        context["public"]["redacted_output"]["sha256"] = sha256(produced["redacted_output"])
        bundle = build(context, root)  # proves the draft builds; no receipt is written
    except Exception:
        for path in target.iterdir():
            path.unlink()
        if created:
            target.rmdir()
        raise
    (target / "context.json").write_text(json.dumps(context, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"context": f"{dir_rel}/context.json", "records": len(bundle["records"]),
            "draft_fields": find_drafts(context), "source_overlap_metrics_not_refused": overlap}
