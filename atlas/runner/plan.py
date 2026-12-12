"""Load and check a run plan, and resolve its inputs against their pinned hashes."""

from __future__ import annotations

from pathlib import Path

from ..contract import ContractError, load_json, read_artifact, sha256
from . import PLAN_SCHEMA

PROVIDERS = {"anthropic": "https://api.anthropic.com/v1/messages"}
INPUT_KEYS = ("instrument", "run_prompt", "source_pdf")
EFFORTS = {None, "low", "medium", "high", "xhigh", "max"}


def need(mapping: dict, key: str, kind, where: str):
    if key not in mapping or not isinstance(mapping[key], kind):
        raise ContractError(f"INVALID_PLAN: {where}.{key}")
    return mapping[key]


def validate(plan: dict) -> dict:
    """Return the plan if it is well formed; raise ContractError naming the first problem."""
    if plan.get("schema") != PLAN_SCHEMA:
        raise ContractError("UNSUPPORTED_PLAN_SCHEMA")
    for key in ("id", "stage", "provider", "model", "anthropic_version", "declared_at", "declared_by"):
        need(plan, key, str, "plan")
    if plan["provider"] not in PROVIDERS:
        raise ContractError(f"UNSUPPORTED_PROVIDER: {plan['provider']}")
    max_tokens = need(plan, "max_tokens", int, "plan")
    if not 1 <= max_tokens <= 128000:
        raise ContractError("INVALID_PLAN: plan.max_tokens outside 1..128000")
    if plan.get("effort") not in EFFORTS:
        raise ContractError("INVALID_PLAN: plan.effort")
    if plan.get("tools") != []:
        raise ContractError("INVALID_PLAN: plan.tools must be [] (no tools in stage-1 runs)")
    inputs = need(plan, "inputs", dict, "plan")
    for key in INPUT_KEYS:
        item = need(inputs, key, dict, "plan.inputs")
        digest = need(item, "sha256", str, f"plan.inputs.{key}")
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ContractError(f"INVALID_PLAN: plan.inputs.{key}.sha256")
        need(item, "title", str, f"plan.inputs.{key}")
        if key != "source_pdf":
            need(item, "path", str, f"plan.inputs.{key}")
    order = need(plan, "content_order", list, "plan")
    if sorted(order) != sorted(INPUT_KEYS) or order[-1] != "run_prompt":
        raise ContractError("INVALID_PLAN: content_order must list the three inputs once, run_prompt last")
    return plan


def load(path: Path) -> tuple[dict, bytes]:
    data = path.read_bytes()
    return validate(load_json(data)), data


def resolve_inputs(plan: dict, root: Path, pdf_path: Path) -> dict:
    """Read every input and check it against the plan's pinned hash. Nothing is sent before this passes."""
    resolved = {}
    for key in ("instrument", "run_prompt"):
        decl = plan["inputs"][key]
        data = read_artifact(root, {"path": decl["path"], "sha256": decl["sha256"]})
        resolved[key] = {"bytes": data, "sha256": sha256(data), "size": len(data)}
    pdf = pdf_path.read_bytes()
    decl = plan["inputs"]["source_pdf"]
    if sha256(pdf) != decl["sha256"]:
        raise ContractError("INPUT_HASH_MISMATCH: source_pdf")
    if "bytes" in decl and decl["bytes"] != len(pdf):
        raise ContractError("INPUT_SIZE_MISMATCH: source_pdf")
    if not pdf.startswith(b"%PDF-"):
        raise ContractError("SOURCE_NOT_PDF")
    resolved["source_pdf"] = {"bytes": pdf, "sha256": sha256(pdf), "size": len(pdf)}
    return resolved
