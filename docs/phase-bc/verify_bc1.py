"""Reproduce BC-1 review logs with existing Atlas APIs; no product mutations.

Run from any directory with Python 3.11. Optional --cross-python tests another
interpreter. All ledgers/output bundles are temporary; only review logs/results
are written under docs/phase-bc/. This is not an agent/executor framework.
"""

import argparse
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from atlas.contract import canonical, sha256
from atlas.ledger import append, export, read_export

BASE = "11edede42be410e45cf033166c554670596b35b7"
RECEIPT = "tests/atlas/receipts/shen-aug10-legacy-raw"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cross-python", type=Path)
    args = parser.parse_args()
    if sys.version_info[:2] != (3, 11):
        parser.error("record the required baseline with Python 3.11")
    docs = ROOT / "docs/phase-bc"
    logs = docs / "logs"
    logs.mkdir(exist_ok=True)
    results = []

    def run(label, command, expected=0):
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
        log = "Command: " + canonical(command) + "\nExpected exit: " + str(expected)
        log += "\nActual exit: " + str(result.returncode) + "\n\n" + result.stdout + result.stderr
        (logs / (label + ".txt")).write_text(log)
        entry = {"label": label, "command": command, "expected_exit": expected,
                 "actual_exit": result.returncode, "pass": result.returncode == expected,
                 "log": "docs/phase-bc/logs/" + label + ".txt"}
        results.append(entry)
        if not entry["pass"]:
            raise RuntimeError(log)
        return result

    py = sys.executable
    run("unit-tests-python311", [py, "-m", "unittest", "discover", "-s", "tests/atlas", "-p", "test_*.py", "-v"])
    run("checker-regression", [py, "tests/test-citation-network-checker.py"])
    groups = [
        ("atlas", "tests/atlas/receipts/*/manifest.json"),
        ("atlas.claims", "tests/atlas/claims/receipts/*/manifest.json"),
        ("atlas.extraction", "tests/atlas/extraction/*/receipt/manifest.json"),
        ("atlas.question", "tests/atlas/question/*/receipt/manifest.json"),
        ("atlas", "examples/research/*/citation-network/atlas-receipt/manifest.json"),
        ("atlas.claims", "examples/research/*/citation-network/claims-receipt/manifest.json"),
        ("atlas.maplink", "tests/atlas/maplink/*/receipt/manifest.json"),
        ("atlas.challenge", "tests/atlas/challenge/*/receipt/manifest.json"),
    ]
    replays = []
    for module, pattern in groups:
        for manifest in sorted(ROOT.glob(pattern)):
            if any(p.startswith("historical-") for p in manifest.parts):
                continue
            rel = manifest.relative_to(ROOT).as_posix()
            records = manifest.with_name("records.jsonl").relative_to(ROOT).as_posix()
            run("content-replay-%02d" % len(replays),
                [py, "-m", module, "replay", rel, records, "--level", "content"])
            replays.append({"module": module, "manifest": rel})
    if len(replays) != 14:
        raise AssertionError(("expected 13 old + 1 new current receipt", len(replays)))
    run("new-receipt-strict-python311", [py, "-m", "atlas", "replay",
        RECEIPT + "/manifest.json", RECEIPT + "/records.jsonl", "--level", "strict"])
    sets = [p.relative_to(ROOT).as_posix() for p in sorted(ROOT.glob("tests/atlas/retrieval/*/set.json"))]
    run("retrieval-offline", [py, "-m", "atlas.retrieval", "check", *sets])
    run("reader-views", [py, "-m", "atlas.view", "check-all"])

    # Separate observed CLI preservation from the diagnostic exit code.
    with tempfile.TemporaryDirectory(prefix="bc1-verification-") as directory:
        temp = Path(directory)
        ledger, out = temp / "ledger.sqlite", temp / "raw"
        old = read_export((ROOT / "tests/atlas/receipts/shen-known-bad/records.jsonl").read_bytes())
        append(ledger, old)
        before = export(ledger)
        result = run("raw-cli-retention", [py, "-m", "atlas", "import",
            "tests/atlas/shen-aug10-legacy-raw.json", "--out", str(out), "--ledger", str(ledger)], expected=1)
        message = json.loads(result.stdout)
        records = read_export((out / "records.jsonl").read_bytes())
        audit = next(r for r in records if r["type"] == "AuditRun")
        manifest = next(r for r in records if r["type"] == "RunManifest")
        axes = {
            "preservation": {"exit": result.returncode, "records_in_bundle": len(records),
                "ledger_before": len(before.splitlines()), "ledger_after": len(export(ledger).splitlines()),
                "raw_sha256": audit["output_sha256"], "files": sorted(p.name for p in out.iterdir())},
            "grammar": {"syntax": audit["syntax"], "findings": sum(r["type"] == "AuditFinding" for r in records),
                "scorecard_rows": len(audit["native_scorecard"]), "issues": len(audit["native_parse_issues"]),
                "checker_results": [x for x in manifest["checker"]["report"].splitlines()
                                    if x.startswith(("STRUCTURAL_RESULT", "CONTENT_RESULT"))]},
            "producing_instrument_compliance": audit["producing_instrument_compliance"],
            "replay": "new/current receipts content-replayed under recorded Python 3.11; strict checked separately",
            "scientific_validation": message["scientific_validation"],
            "review_count": sum(r["type"] == "ReviewDecision" for r in records),
        }
        (docs / "five-axes.json").write_text(json.dumps(axes, indent=2) + "\n")
        assert axes["preservation"]["ledger_after"] - axes["preservation"]["ledger_before"] == 4

    if args.cross_python:
        cross = str(args.cross_python.resolve())
        version = subprocess.check_output([cross, "-c", "import platform; print(platform.python_version())"], text=True).strip()
        if version == platform.python_version():
            raise ValueError("cross-python must identify a different version for the expected strict mismatch")
        run("new-receipt-content-cross", [cross, "-m", "atlas", "replay",
            RECEIPT + "/manifest.json", RECEIPT + "/records.jsonl", "--level", "content"])
        run("new-receipt-strict-cross-expected-mismatch", [cross, "-m", "atlas", "replay",
            RECEIPT + "/manifest.json", RECEIPT + "/records.jsonl", "--level", "strict"], expected=2)

    # NI-10: inspect every pre-existing tracked path, not just the core module names.
    old_paths = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", BASE], cwd=ROOT, text=True).splitlines()
    permitted = {"README.md", "docs/atlas/CHANGELOG.md"}
    protected = []
    for path in old_paths:
        if path in permitted:
            continue
        expected = subprocess.check_output(["git", "rev-parse", BASE + ":" + path], cwd=ROOT, text=True).strip()
        actual = subprocess.check_output(["git", "hash-object", path], cwd=ROOT, text=True).strip()
        if expected != actual:
            raise AssertionError(("changed pre-existing protected path", path))
        protected.append({"path": path, "git_blob": actual})
    (docs / "protected-baseline.json").write_text(json.dumps({"baseline": BASE,
        "permitted_integration_documentation": sorted(permitted), "unchanged_paths": protected}, indent=2) + "\n")
    summary = {"baseline": BASE, "python": platform.python_version(), "interpreter": py,
        "current_receipt_replays": replays, "protected_preexisting_paths": len(protected),
        "commands": results, "all_expected_exits": all(r["pass"] for r in results),
        "scope": "BC-1 deterministic software verification; scientific validation not performed"}
    (docs / "verification-results.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(canonical({"commands": len(results), "replays": len(replays),
        "protected_paths": len(protected), "all_expected_exits": summary["all_expected_exits"]}))


if __name__ == "__main__":
    main()
