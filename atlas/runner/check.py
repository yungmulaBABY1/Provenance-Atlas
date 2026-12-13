"""Private anchor check of a completed run: the local extraction stage, run into the run directory.

Reuses atlas.extraction (parser, matcher, redaction, the CLI's readability gate and source-overlap
refusal) without changing it. Nothing is written to the repository. The check uses a throwaway
source packet with no public excerpts, so every quote is withheld in the redacted copy.

Writes to the run directory:
  check.json                 always: status PASS or REFUSED, counts, tool, hashes
  anchor-verification.json   only on PASS
  output-redacted.md         only on PASS

What PASS means: the output is machine-readable, every quote was matched against the PDF's
pdftotext extraction, and the redacted copy keeps no source text in block quotes or anchor
lines. Text matching only. It says nothing about whether any claim is correct.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path
import subprocess
import tempfile

from ..contract import ContractError, canonical, load_json, sha256
from ..extraction import local
from ..extraction.__main__ import check_local_gate, check_source_overlap

CHECK_SCHEMA = "atlas-run-check/0.1"
COMMAND = ["pdftotext", "-enc", "UTF-8", "<pdf>", "<out>"]
PACKET_ID = "RUN_SOURCE"


def tool_version() -> str:
    try:
        result = subprocess.run(["pdftotext", "-v"], capture_output=True, text=True, check=False)
    except FileNotFoundError as exc:
        raise ContractError("PDFTOTEXT_MISSING: install poppler-utils") from exc
    return (result.stderr or result.stdout).splitlines()[0].strip()


def summarize(av: dict, overlap: dict) -> dict:
    anchors = av["anchors"]
    quotes = [a for a in anchors if a["kind"] == "QUOTE"]
    states = Counter(a["match"]["state"] for a in quotes if a["match"])
    return {
        "anchors": len(anchors),
        "by_kind": dict(sorted(Counter(a["kind"] for a in anchors).items())),
        "quote_match_states": dict(sorted(states.items())),
        "quotes_located": sum(1 for a in quotes if a["match"] and a["match"]["found_page"] is not None),
        "quotes_on_stated_page": sum(1 for a in quotes if a["page_consistent"]),
        "quotes_published_verbatim": sum(1 for a in anchors if a["published_verbatim"]),
        "overlap_metrics_not_refused": overlap,
    }


def check_run(run_dir: Path, pdf_path: Path, *, tool=None) -> dict:
    """Run the anchor check for one run directory. Returns check.json's content."""
    receipt = load_json((run_dir / "receipt.json").read_bytes())
    if receipt["status"] != "COMPLETE":
        raise ContractError(f"RUN_NOT_COMPLETE: {receipt['status']}")
    for name in ("check.json", "anchor-verification.json", "output-redacted.md"):
        if (run_dir / name).exists():
            raise ContractError(f"CHECK_ALREADY_PRESENT: {name}")
    full = (run_dir / "output.md").read_bytes()
    if sha256(full) != receipt["response"]["output"]["sha256"]:
        raise ContractError("OUTPUT_HASH_MISMATCH: output.md differs from the receipt")
    pdf = pdf_path.read_bytes()
    if sha256(pdf) != receipt["inputs"]["source_pdf"]["sha256"]:
        raise ContractError("SOURCE_PDF_HASH_MISMATCH: not the PDF this run was sent")

    version = (tool or tool_version)()
    text = local.run_pdftotext(pdf, version, COMMAND)
    extraction = {"tool": version, "command": COMMAND, "output_sha256": sha256(text.encode("utf-8")),
                  "output_characters": len(text)}
    result = {"schema": CHECK_SCHEMA, "run_plan": receipt["plan"]["id"],
              "receipt_sha256": sha256((run_dir / "receipt.json").read_bytes()),
              "full_output_sha256": receipt["response"]["output"]["sha256"],
              "pdf_sha256": sha256(pdf), "extraction": extraction,
              "meaning": "Text matching against the PDF extraction only; says nothing about whether any claim is correct."}

    packet = canonical({"packet": None, "sources": {PACKET_ID: {"excerpts": []}}}).encode("utf-8")
    context = {"source": {"packet_source_id": PACKET_ID,
                          "sources_json": {"path": "SOURCES.json", "sha256": sha256(packet)},
                          "extraction": extraction},
               "local": {"full_output_sha256": sha256(full), "pdf_sha256": sha256(pdf),
                         "evidence_anchor_ids": [], "excerpt_dir": "excerpts"}}
    try:
        with tempfile.TemporaryDirectory(prefix="atlas-check-") as directory:
            root = Path(directory)
            (root / "SOURCES.json").write_bytes(packet)
            produced = local.produce(context, root, full, pdf)
            check_local_gate(full, produced)
            overlap = check_source_overlap(context, root, full, pdf, produced)
    except ContractError as exc:
        result.update(status="REFUSED", reason=str(exc))
        (run_dir / "check.json").write_text(canonical(result) + "\n", encoding="utf-8")
        return result

    av = load_json(produced["anchor_verification"])
    result.update(status="PASS", summary=summarize(av, overlap),
                  files={"anchor_verification": sha256(produced["anchor_verification"]),
                         "redacted_output": sha256(produced["redacted_output"])})
    (run_dir / "anchor-verification.json").write_bytes(produced["anchor_verification"])
    (run_dir / "output-redacted.md").write_bytes(produced["redacted_output"])
    (run_dir / "check.json").write_text(canonical(result) + "\n", encoding="utf-8")
    return result
