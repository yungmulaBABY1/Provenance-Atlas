"""BC-1: raw history preservation is separate from grammar and scientific validity.

NI expectations were frozen against main 11edede before this increment. All
ledgers/CLI outputs here are temporary. No historical model execution is claimed.
"""

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from atlas.adapter import build
from atlas.contract import ContractError, canonical, sha256
from atlas.ledger import append, export, read_export
from atlas.replay import replay


ROOT = Path(__file__).resolve().parents[2]
CONTEXT_PATH = ROOT / "tests/atlas/shen-aug10-legacy-raw.json"
OLD_CONTEXT_PATH = ROOT / "tests/atlas/shen-known-bad.json"
RECEIPT = ROOT / "tests/atlas/receipts/shen-aug10-legacy-raw"
OLD_RECEIPT = ROOT / "tests/atlas/receipts/shen-known-bad"
RAW_SHA256 = "e59149379c92a44d84720a2f28d1ab8e5a3cc719e07e07ba16b3305d6cb691bb"
HISTORICAL_BLOB = "ee06277c7bca60b3dd6982af897768080e1b3dc8"
HISTORICAL_VERIFICATION = "DECLARED_FILE_IDENTITY_RESOLVES_IN_GIT; EXECUTION_NOT_VERIFIED"
GRAMMAR_LIMIT = (
    "HISTORICAL GRAMMAR (citation-network blob ee06277c): current parser issue codes, "
    "including PARTIAL_OUTPUT, describe incompatibility with a later grammar; they "
    "do not establish historical incompleteness or producing-instrument compliance."
)


def one(records, kind):
    found = [r for r in records if r["type"] == kind]
    if len(found) != 1:
        raise AssertionError((kind, len(found)))
    return found[0]


class ShenHistoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context = json.loads(CONTEXT_PATH.read_text())
        cls.old_context = json.loads(OLD_CONTEXT_PATH.read_text())
        cls.raw = (ROOT / cls.context["output"]["path"]).read_bytes()
        cls.expected = json.loads((ROOT / "docs/phase-bc/shen-aug10-native-expectations.json").read_text())
        cls.bundle = build(cls.context, ROOT)
        cls.stored_bytes = (RECEIPT / "records.jsonl").read_bytes()
        cls.stored = read_export(cls.stored_bytes)
        cls.old = read_export((OLD_RECEIPT / "records.jsonl").read_bytes())

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="shen-history-test-")
        self.addCleanup(self.temp.cleanup)
        self.tmp = Path(self.temp.name)
        self.ledger = self.tmp / "ledger.sqlite"

    def import_cli(self, context, out):
        path = self.tmp / "context.json"
        path.write_text(canonical(context) + "\n")
        return subprocess.run(
            [sys.executable, "-m", "atlas", "import", str(path), "--root", str(ROOT),
             "--out", str(out), "--ledger", str(self.ledger)],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )

    def test_ni01_raw_bytes_native_zeros_and_total_survive(self):
        run = one(self.stored, "AuditRun")
        self.assertEqual(run["raw_output_text"].encode("utf-8"), self.raw)
        self.assertEqual(sha256(self.raw), RAW_SHA256)
        self.assertEqual(run["output_sha256"], RAW_SHA256)
        self.assertEqual(run["native_scorecard"], self.expected["native_scorecard"])
        zeros = [r for r in run["native_scorecard"] if r["fields"].get("Score (0–3)") == "0"]
        self.assertEqual(len(zeros), 4)
        total = [r for r in run["native_scorecard"] if r["fields"].get("Dimension") == "TOTAL"]
        self.assertEqual(len(total), 1)
        self.assertIn("10/30", total[0]["raw"])

    def test_ni02_modern_diagnostics_do_not_claim_historical_incompleteness(self):
        run = one(self.stored, "AuditRun")
        manifest = one(self.stored, "RunManifest")
        self.assertFalse([r for r in self.stored if r["type"] == "AuditFinding"])
        self.assertEqual(len(run["native_scorecard"]), 11)
        self.assertEqual(len(run["native_parse_issues"]), 35)
        self.assertEqual(run["native_parse_issues"], self.expected["native_parse_issues"])
        self.assertEqual(run["native_parse_issues"][0]["code"], "PARTIAL_OUTPUT")
        self.assertIn("STRUCTURAL_RESULT\tPASS", manifest["checker"]["report"].splitlines())
        self.assertIn("CONTENT_RESULT\tFAIL", manifest["checker"]["report"].splitlines())
        self.assertIn(GRAMMAR_LIMIT, manifest["input_context"]["corpus"]["limitations"])

    def test_ni03_shared_payloads_unchanged_two_episodes_and_quarantine(self):
        for key in ("works", "sources"):
            self.assertEqual(canonical(self.context[key]), canonical(self.old_context[key]))
        self.assertEqual(append(self.ledger, self.old), 13)
        self.assertEqual(append(self.ledger, self.stored), 4)
        combined = read_export(export(self.ledger))
        self.assertEqual(len(combined), 17)
        by_id = {r["id"]: r for r in combined}
        for old in self.old:
            self.assertEqual(canonical(by_id[old["id"]]), canonical(old))
        self.assertEqual(sum(r["type"] == "AuditRun" for r in combined), 2)
        findings = [r for r in combined if r["type"] == "AuditFinding"]
        self.assertEqual(len(findings), 6)
        self.assertTrue(all(r["import_status"] == "QUARANTINED" for r in findings))

    def test_ni04_controlled_unknowns_and_historical_identity_guard(self):
        run = one(self.stored, "AuditRun")
        self.assertEqual(run["historical_instrument"], {
            "identity": HISTORICAL_BLOB, "verification": HISTORICAL_VERIFICATION,
        })
        for actor in ("model", "runner"):
            self.assertEqual(run[actor], {
                "identity": "UNKNOWN", "verification": "NOT_ESTABLISHED_FOR_THIS_ARTIFACT",
            })
        self.assertEqual(run["origin"], "LEGACY_REGRESSION_FIXTURE")
        self.assertEqual(run["exposure"], {
            "prior_outputs_seen": "UNKNOWN", "independence": "UNKNOWN",
            "basis": "Archived metadata declares a sequential run; this artifact is the pre-leads branch. Actual prior context and isolation are not verified.",
        })
        self.assertNotEqual(run["historical_instrument"]["verification"], "VERIFIED")
        self.assertNotEqual(HISTORICAL_BLOB, run["validation_instrument"]["git_blob_sha1"])
        self.assertEqual(run["producing_instrument_compliance"], "UNDETERMINED")
        self.assertEqual(run["independence"], "NOT_ESTABLISHED_BY_IMPORT")
        self.assertEqual(one(self.stored, "SourceReadReceipt")["state"], "NOT_RETRIEVED")

    def test_ni04b_verified_word_does_not_bridge_different_instrument(self):
        mutated = copy.deepcopy(self.context)
        mutated["run"]["historical_instrument"]["verification"] = "VERIFIED"
        run = one(build(mutated, ROOT)["records"], "AuditRun")
        self.assertEqual(run["historical_instrument"]["identity"], HISTORICAL_BLOB)
        self.assertEqual(run["producing_instrument_compliance"], "UNDETERMINED")

    def test_ni05_no_reviews_attached_old_target_mismatch_retained(self):
        self.assertEqual(self.context["reviews"], [])
        self.assertFalse([r for r in self.stored if r["type"] == "ReviewDecision"])
        append(self.ledger, self.old)
        append(self.ledger, self.stored)
        combined = read_export(export(self.ledger))
        review = one(combined, "ReviewDecision")
        self.assertEqual(review["target_binding"], "TARGET_MISMATCH")
        self.assertEqual(review, one(self.old, "ReviewDecision"))
        self.assertTrue(all(review["id"] not in r["refs"] for r in combined if r["type"] == "AuditRun"))

    def test_ni06_identical_append_and_conflicting_shared_id(self):
        append(self.ledger, self.old)
        append(self.ledger, self.stored)
        before = export(self.ledger)
        self.assertEqual(append(self.ledger, self.stored), 0)
        self.assertEqual(export(self.ledger), before)
        changed = copy.deepcopy(self.context)
        changed["works"][0]["identity_basis"] += " changed"
        with self.assertRaisesRegex(ContractError, "ID_CONTENT_CONFLICT"):
            append(self.ledger, build(changed, ROOT)["records"])
        self.assertEqual(export(self.ledger), before)

    def test_ni07_new_receipt_content_replays_and_is_ci_enrolled(self):
        result = replay((RECEIPT / "manifest.json").read_bytes(), self.stored_bytes, ROOT, "content")
        self.assertEqual(result["replay"], "PASS")
        self.assertFalse(RECEIPT.name.startswith("historical-"))
        current = [p for p in RECEIPT.parent.iterdir() if p.is_dir() and not p.name.startswith("historical-")]
        self.assertEqual(len(current), 7)
        self.assertIn(RECEIPT, current)

    def test_ni08_no_derived_scientific_or_network_verdict(self):
        self.assertEqual({r["type"] for r in self.stored}, {
            "Work", "SourceVersion", "SourceReadReceipt", "CorpusScope", "AuditRun", "RunManifest",
        })
        run = one(self.stored, "AuditRun")
        for key in ("current_score", "risk_score", "network_label", "scientific_validity", "clean_display"):
            self.assertNotIn(key, run)
        self.assertEqual(run["human_review"], "NOT_RECORDED")
        self.assertEqual(run["semantic_review"], "SEMANTIC_REVIEW_REQUIRED")
        self.assertEqual(run["public_release"], "NOT_REVIEWED")
        self.assertIsNone(run["imported_null_assertion"])

    def test_ni09_lossless_export_retains_legacy_false(self):
        self.assertEqual(len(self.stored), 6)
        self.assertIs(one(self.stored, "AuditRun")["paper_clean"], False)
        append(self.ledger, self.stored)
        self.assertEqual(export(self.ledger), self.stored_bytes)
        restored = self.tmp / "restored.sqlite"
        append(restored, read_export(export(self.ledger)))
        self.assertEqual(export(restored), self.stored_bytes)

    def test_ni11_cli_five_axes_retention_grammar_compliance_replay_validity(self):
        append(self.ledger, self.old)
        out = self.tmp / "out"
        result = self.import_cli(self.context, out)
        self.assertEqual(result.returncode, 1, result.stderr)
        message = json.loads(result.stdout)
        self.assertEqual(message["records"], 6)
        self.assertEqual(message["scientific_validation"], "NOT_PERFORMED")
        self.assertEqual((message["syntax"], message["checker"]), ("FAIL", "FAIL"))
        self.assertEqual(len(read_export(export(self.ledger))), 17)
        self.assertEqual({p.name for p in out.iterdir()}, {"records.jsonl", "manifest.json", "SHA256SUMS"})
        records = read_export((out / "records.jsonl").read_bytes())
        run = one(records, "AuditRun")
        self.assertEqual(run["raw_output_text"].encode(), self.raw)
        self.assertEqual(run["output_sha256"], RAW_SHA256)
        self.assertEqual(len(run["native_parse_issues"]), 35)
        self.assertFalse([r for r in records if r["type"] == "AuditFinding"])
        self.assertEqual(run["producing_instrument_compliance"], "UNDETERMINED")
        manifest = (out / "manifest.json").read_bytes()
        for level in ("strict", "content"):
            checked = replay(manifest, (out / "records.jsonl").read_bytes(), ROOT, level)
            self.assertEqual(checked["replay"], "PASS")
        sums = (out / "SHA256SUMS").read_text().splitlines()
        self.assertEqual(sums, [sha256((out / "records.jsonl").read_bytes()) + "  records.jsonl"])

    def test_ni11b_preappend_refusals_do_not_change_ledger_or_files(self):
        append(self.ledger, self.old)
        for case, error in (("work-conflict", "ID_CONTENT_CONFLICT"),
                            ("wrong-hash", "INPUT_HASH_MISMATCH"),
                            ("out-collision", "ID_CONTENT_CONFLICT")):
            with self.subTest(case=case):
                context = copy.deepcopy(self.context)
                out = self.tmp / case
                if case == "work-conflict":
                    context["works"][0]["identity_basis"] += " conflict"
                elif case == "wrong-hash":
                    context["output"]["sha256"] = "0" * 64
                else:
                    out.mkdir()
                    (out / "records.jsonl").write_bytes(b"pre-existing collision marker\n")
                files_before = {p.name: p.read_bytes() for p in out.iterdir()} if out.exists() else {}
                before = export(self.ledger)
                result = self.import_cli(context, out)
                self.assertEqual(result.returncode, 2)
                self.assertIn(error, result.stderr)
                self.assertEqual(export(self.ledger), before)
                files_after = {p.name: p.read_bytes() for p in out.iterdir()} if out.exists() else {}
                self.assertEqual(files_after, files_before)

    def test_ni11c_repeated_cli_import_preserves_files_and_ledger(self):
        append(self.ledger, self.old)
        out = self.tmp / "repeat"
        self.assertEqual(self.import_cli(self.context, out).returncode, 1)
        before = export(self.ledger)
        files_before = {p.name: p.read_bytes() for p in out.iterdir()}
        result = self.import_cli(self.context, out)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(export(self.ledger), before)
        self.assertEqual({p.name: p.read_bytes() for p in out.iterdir()}, files_before)


if __name__ == "__main__":
    unittest.main()
