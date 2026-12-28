"""Regression tests from the December 2026 code review (findings F1-F13).

Two kinds of test live here.

KnownDefectTests state the behaviour the code should have and does not have
yet. Each one runs in full. If it fails exactly as the review recorded, it is
reported as skipped with the finding id ("KNOWN DEFECT F1: ..."). If it fails
in any other way, it errors. If it passes, it fails with "now fixed": the fix
must remove its @known_defect marker in the same change.

CheckCoverageTests pass today. Each one pins a check that a mutation in the
review could delete without any existing test noticing (F8). They build
bundles at test time, so they do not depend on committed receipts or on the
source-file hashes inside them.

None of these tests decides whether any audit, claim or review is correct.
"""

import copy
import functools
import json
from pathlib import Path
import re
import shutil
import sqlite3
import tempfile
import unittest

from atlas.adapter import build
from atlas.claims.link import build as link_build
from atlas.contract import ContractError, canonical, digest, passage_hash, sha256
from atlas.integrity import SHARED_TYPES
from atlas.ledger import append, connect, export, read_export
from atlas.native import parse
from atlas.replay import replay
from atlas.sources import assess_checks, inspect_sources
from test_adapter import POWER, ROOT, SHEN
from test_claims import BASELINE, CONTEXT, CONTRACT, REVIEWED, of_type
from test_integrity import raw_jsonl


def rehash(records, run_id):
    """Recompute one run's manifest hash without validating, so a test can forge a bundle."""
    manifest = next(r for r in records if r["type"] == "RunManifest" and r["audit_run_id"] == run_id)
    ids = set(manifest["record_ids"])
    body = sorted((r for r in records if r["id"] in ids), key=lambda r: r["id"])
    manifest["records_before_manifest_sha256"] = sha256(raw_jsonl(body))
    return records


def known_defect(finding, symptom):
    """Mark a test of correct behaviour that currently fails with `symptom` (a regex)."""
    def wrap(test):
        @functools.wraps(test)
        def run(self):
            try:
                test(self)
            except Exception as exc:
                observed = f"{type(exc).__name__}: {exc}"
                if re.search(symptom, observed):
                    self.skipTest(f"KNOWN DEFECT {finding}: {observed[:160]}")
                raise
            self.fail(f"{finding} now fixed: remove its @known_defect marker")
        return run
    return wrap


def first(records, kind):
    return next(r for r in records if r["type"] == kind)


class Ledger:
    """A temp directory for ledger files."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.dir = Path(self.temp.name)

    @classmethod
    def setUpClass(cls):
        cls.power = build(copy.deepcopy(POWER), ROOT)
        cls.shen = build(copy.deepcopy(SHEN), ROOT)

    def records(self, bundle="power"):
        return copy.deepcopy(getattr(self, bundle)["records"])


class KnownDefectTests(Ledger, unittest.TestCase):
    @known_defect("F1", r"INVALID_MANIFEST_COVERAGE: .* has more than one manifest")
    def test_ledger_stays_exportable_after_any_accepted_append(self):
        db = self.dir / "ledger.sqlite"
        records = self.records()
        append(db, records)
        # A batch that is valid on its own: the same run, under a second manifest id.
        manifest = first(records, "RunManifest")
        twin = dict(copy.deepcopy(manifest), id=manifest["id"] + "-copy")
        batch = [r for r in records if r is not manifest] + [twin]
        read_export(raw_jsonl(batch))
        try:
            append(db, batch)
        except ContractError:
            pass  # Refusing the batch is a fix.
        export(db)  # Accepting it and then refusing to export is the defect.

    @known_defect("F4", r"ContractError not raised")
    def test_restore_rejects_an_assessment_the_adapter_never_derives(self):
        records = self.records()
        finding = first(records, "AuditFinding")
        self.assertNotEqual(finding["assessment"], "SUPPORTED_BY_HUMAN_REVIEW")
        finding["assessment"] = "SUPPORTED_BY_HUMAN_REVIEW"
        rehash(records, finding["audit_run_id"])
        with self.assertRaises(ContractError):
            append(self.dir / "ledger.sqlite", read_export(raw_jsonl(records)))

    @known_defect("F4", r"ContractError not raised")
    def test_restore_rejects_a_lifted_quarantine(self):
        records = self.records("shen")
        run = first(records, "AuditRun")
        self.assertEqual(run["syntax"], "FAIL")
        self.assertTrue(run["native_parse_issues"])
        run["syntax"] = run["checker_status"] = "PASS"
        for item in records:
            if item["type"] == "AuditFinding":
                item["import_status"] = "IMPORTED_UNADJUDICATED"
        rehash(records, run["id"])
        with self.assertRaises(ContractError):
            append(self.dir / "ledger.sqlite", read_export(raw_jsonl(records)))

    @known_defect("F12", r"DatabaseError not raised")
    def test_insert_or_replace_cannot_overwrite_a_row(self):
        db = self.dir / "ledger.sqlite"
        records = self.records()
        append(db, records)
        work = first(records, "Work")
        forged = copy.deepcopy(work)
        forged["metadata"]["title"] = "FORGED"
        payload = canonical(forged)
        with sqlite3.connect(db) as conn, self.assertRaises(sqlite3.DatabaseError):
            conn.execute("INSERT OR REPLACE INTO records VALUES (?, ?, ?)",
                         (work["id"], payload, sha256(payload.encode("utf-8"))))

    @known_defect("F13", r"EXPORT_WROTE_TO_DATABASE")
    def test_export_refuses_and_leaves_a_non_ledger_database_alone(self):
        db = self.dir / "notes.sqlite"
        with sqlite3.connect(db) as conn:
            conn.execute("CREATE TABLE notes (x TEXT)")

        def schema():
            with sqlite3.connect(db) as conn:
                return sorted(conn.execute("SELECT type, name FROM sqlite_master").fetchall())

        before = schema()
        try:
            export(db)
            refused = False
        except ContractError:
            refused = True
        self.assertEqual(schema(), before, "EXPORT_WROTE_TO_DATABASE")
        self.assertTrue(refused, "EXPORT_ACCEPTED_A_NON_LEDGER")


class LinkedCopy:
    """Import a changed copy of the reviewed power-posing output, then claim-link it."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        paths = set(BASELINE["files"]) | {REVIEWED["output"]["path"], CONTRACT}
        paths.update(a["path"] for a in REVIEWED["declared_inputs"])
        paths.update(r["artifact"]["path"] for r in REVIEWED["reviews"])
        for path in paths:
            dest = self.root / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, dest)
        self.output = (ROOT / REVIEWED["output"]["path"]).read_text(encoding="utf-8")

    def link(self, text, ctx=None):
        ctx = copy.deepcopy(ctx or REVIEWED)
        path = self.root / ctx["output"]["path"]
        path.write_text(text, encoding="utf-8")
        ctx["output"]["sha256"] = sha256(path.read_bytes())
        imported = build(ctx, self.root)
        out = self.root / "dep"
        out.mkdir(exist_ok=True)
        (out / "manifest.json").write_bytes((canonical(imported["manifest"]) + "\n").encode("utf-8"))
        (out / "records.jsonl").write_bytes(imported["jsonl"])
        link_ctx = copy.deepcopy(CONTEXT)
        link_ctx["dependency"]["manifest"] = {"path": "dep/manifest.json",
                                              "sha256": sha256((out / "manifest.json").read_bytes())}
        link_ctx["dependency"]["records"] = {"path": "dep/records.jsonl",
                                             "sha256": sha256((out / "records.jsonl").read_bytes())}
        return imported, link_build(link_ctx, self.root)


class FindingIdentityDefectTests(LinkedCopy, unittest.TestCase):
    @known_defect("F2", r"REVIEW_ON_ANOTHER_FINDING")
    def test_claim_links_keep_reviews_on_the_finding_the_import_bound_them_to(self):
        # Swap the two written headings. The reviews follow their finding to its new number.
        lines = self.output.split("\n")
        a, b = lines.index("Finding 1"), lines.index("Finding 2")
        lines[a], lines[b] = "Finding 2", "Finding 1"
        text = "\n".join(lines)
        out_sha = sha256(text.encode("utf-8"))
        native = {f["number"]: f for f in parse(text)["findings"]}
        ctx = copy.deepcopy(REVIEWED)
        ctx["finding_checks"] = {"2": ctx["finding_checks"]["1"], "1": ctx["finding_checks"]["2"]}
        for review in ctx["reviews"]:
            path = self.root / review["artifact"]["path"]
            art = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(art["target"]["finding_number"], "1")
            art["target"].update(finding_number="2", output_sha256=out_sha,
                                 finding_native_sha256=digest(native[2]))
            data = (json.dumps(art, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
            path.write_bytes(data)
            review["artifact"]["sha256"] = sha256(data)
        imported, links = self.link(text, ctx)
        findings = {r["id"] for r in imported["records"] if r["type"] == "AuditFinding"}
        bound = {}
        for decision in of_type(imported, "ReviewDecision"):
            self.assertEqual(decision["target_binding"], "MATCH")
            bound[decision["id"]] = [ref for ref in decision["refs"] if ref in findings]
        scopes = of_type(links, "ReviewScope")
        self.assertEqual(len(scopes), len(bound))
        for scope in scopes:
            self.assertEqual([scope["finding_id"]], bound[scope["review_id"]],
                             "REVIEW_ON_ANOTHER_FINDING")


class SpanDefectTests(LinkedCopy, unittest.TestCase):
    TARGET = ("| Target claim | The cited literature independently establishes reliable behavioral "
              "and physiological benefits from brief expansive power poses. |")

    def target_claims(self, bundle):
        return [r for r in of_type(bundle, "TargetAlignment") if r["finding_number"] == "1"]

    def test_unchanged_output_links(self):
        self.assertEqual(self.output.count(self.TARGET), 2)
        _, links = self.link(self.output)
        self.assertTrue(self.target_claims(links))

    @known_defect("F5", r"TARGET_SPAN_UNRESOLVED")
    def test_escaped_pipe_in_a_target_claim_links(self):
        text = self.output.replace(self.TARGET, "| Target claim | Benefits \\| effects of power poses. |", 1)
        self.assertTrue(self.target_claims(self.link(text)[1]))

    @known_defect("F5", r"TARGET_SPAN_UNRESOLVED")
    def test_one_letter_target_claim_links(self):
        text = self.output.replace(self.TARGET, "| Target claim | a |", 1)
        self.assertTrue(self.target_claims(self.link(text)[1]))

    @known_defect("F5", r"TARGET_SPAN_UNRESOLVED")
    def test_form_feed_in_prose_above_the_findings_links(self):
        lines = self.output.split("\n")
        i = next(i for i, line in enumerate(lines)
                 if line.strip() and not line.startswith(("|", "#")) and i < 50)
        lines[i] += "\f(page 2)"
        self.assertTrue(self.target_claims(self.link("\n".join(lines))[1]))


class CheckCoverageTests(Ledger, unittest.TestCase):
    """Each test kills one mutant that survived the review's mutation run."""

    def manifest_bytes(self, manifest=None):
        return (canonical(manifest or self.power["manifest"]) + "\n").encode("utf-8")

    # replay.py: the record comparison (mutant M19).
    def test_replay_names_records_that_differ_from_the_rebuild(self):
        records = self.records()
        finding = first(records, "AuditFinding")
        finding["assessment"] = "SUPPORTED_BY_HUMAN_REVIEW"
        rehash(records, finding["audit_run_id"])
        with self.assertRaisesRegex(ContractError, r"REPLAY_MISMATCH \(content\): records: .*"
                                    + re.escape(finding["id"])):
            replay(self.manifest_bytes(), raw_jsonl(records), ROOT, "content")

    # replay.py: the manifest comparison (mutant M20).
    def test_replay_reports_an_edited_manifest(self):
        self.assertEqual(replay(self.manifest_bytes(), self.power["jsonl"], ROOT, "content")["replay"], "PASS")
        manifest = dict(copy.deepcopy(self.power["manifest"]), id="urn:atlas:edited-manifest")
        with self.assertRaisesRegex(ContractError, r"^REPLAY_MISMATCH \(content\): manifest$"):
            replay(self.manifest_bytes(manifest), self.power["jsonl"], ROOT, "content")

    def write_ledger(self, rows):
        db = self.dir / "ledger.sqlite"
        conn = connect(db)
        with conn:
            conn.executemany("INSERT INTO records VALUES (?, ?, ?)", rows)
        conn.close()
        return db

    def rows(self, change):
        out = []
        for rec in sorted(self.records(), key=lambda r: r["id"]):
            payload = canonical(rec)
            out.append(change(rec, payload) if rec["type"] == "Work" else
                       (rec["id"], payload, sha256(payload.encode("utf-8"))))
        return out

    def test_ledger_rows_round_trip(self):
        db = self.write_ledger(self.rows(lambda rec, payload: (rec["id"], payload,
                                                             sha256(payload.encode("utf-8")))))
        self.assertEqual(export(db), self.power["jsonl"])

    # ledger.py: the per-row checksum (mutant M04).
    def test_export_rejects_a_row_whose_checksum_is_wrong(self):
        db = self.write_ledger(self.rows(lambda rec, payload: (rec["id"], payload, "0" * 64)))
        with self.assertRaisesRegex(ContractError, "LEDGER_HASH_MISMATCH"):
            export(db)

    # ledger.py: the canonical-form check (mutant M05).
    def test_export_rejects_a_row_stored_in_non_canonical_form(self):
        def indented(rec, payload):
            text = json.dumps(rec, ensure_ascii=False, sort_keys=True, indent=1)
            return rec["id"], text, sha256(text.encode("utf-8"))
        db = self.write_ledger(self.rows(indented))
        with self.assertRaisesRegex(ContractError, "LEDGER_CONTENT_MISMATCH"):
            export(db)

    # integrity.py: one manifest per run (mutant M06). Without this check the run
    # is still refused, by the per-record coverage check, but with a diagnostic
    # that no longer names the second manifest.
    def test_second_manifest_for_a_run_is_named(self):
        records = self.records()
        manifest = first(records, "RunManifest")
        twin = dict(copy.deepcopy(manifest), id=manifest["id"] + "-copy")
        with self.assertRaisesRegex(ContractError, "INVALID_MANIFEST_COVERAGE: .* has more than one manifest"):
            read_export(raw_jsonl(records + [twin]))

    # integrity.py: a record must sit in its own run's manifest (mutant M07).
    def test_run_folded_into_another_runs_manifest_rejected(self):
        records = self.records()
        manifest = first(records, "RunManifest")
        ctx = copy.deepcopy(POWER)
        ctx["run"]["id"] += ":second"
        # The second run's own records, without its manifest, listed in the first run's manifest.
        moved = [r for r in build(ctx, ROOT)["records"]
                 if r["type"] != "RunManifest" and r["type"] not in SHARED_TYPES]
        manifest["record_ids"] = sorted({*manifest["record_ids"], *(r["id"] for r in moved)})
        records = list({r["id"]: r for r in [*records, *moved]}.values())
        rehash(records, manifest["audit_run_id"])
        with self.assertRaisesRegex(ContractError, "INVALID_MANIFEST_COVERAGE: " + re.escape(ctx["run"]["id"])
                                    + "/.* is covered by another run's manifest"):
            read_export(raw_jsonl(records))

    # contract.py: the raw output hash (mutant M16).
    def test_edited_raw_output_rejected(self):
        records = self.records()
        run = first(records, "AuditRun")
        run["raw_output_text"] += "\n"
        rehash(records, run["id"])
        with self.assertRaisesRegex(ContractError, "^OUTPUT_HASH_MISMATCH$"):
            read_export(raw_jsonl(records))

    # contract.py: dangling references (mutant M17).
    def test_dangling_reference_rejected(self):
        records = self.records()
        finding = first(records, "AuditFinding")
        finding["refs"] = sorted([*finding["refs"], "urn:atlas:does-not-exist"])
        rehash(records, finding["audit_run_id"])
        with self.assertRaisesRegex(ContractError, "UNRESOLVED_REFERENCE: .* -> urn:atlas:does-not-exist"):
            read_export(raw_jsonl(records))

    # sources.py: metadata cannot stand in for content (mutant M24).
    def test_content_check_on_a_metadata_component_is_ineligible(self):
        with tempfile.TemporaryDirectory() as directory:
            text = "Power posing and risk\nThe effect was replicated."
            data = text.encode("utf-8")
            Path(directory, "source.txt").write_bytes(data)
            source = copy.deepcopy(POWER["sources"][0])
            source.update(text_artifact={"path": "source.txt", "sha256": sha256(data)},
                          access_outcome="AVAILABLE", warnings=[], failed_components=[],
                          version_confidence="EXPLICIT_FIXTURE_ASSIGNMENT",
                          extraction={"engine": "plain-utf8", "version": "1", "configuration": {}},
                          components=[{"id": "title", "kind": "metadata", "start": 0, "end": 21},
                                      {"id": "body", "kind": "section", "start": 22, "end": len(text)}],
                          requested_components=["title", "body"])
            quote = "Power posing and risk"
            passage = {"id": "P1", "source_version_id": source["id"], "component_id": "title",
                       "start": 0, "end": 21, "quote": quote, "normalized_sha256": passage_hash(quote)}
            checks = [{"id": kind, "kind": kind, "scope": "title",
                       "requirements": [{"source_version_id": source["id"], "component_ids": ["title"],
                                         "passage_ids": ["P1"]}]} for kind in ("metadata", "content")]
            context = {"run": POWER["run"], "sources": [source], "passages": [passage], "checks": checks}
            _, receipts, anchors = inspect_sources(context, Path(directory))
            result = assess_checks(context, receipts, anchors)
        self.assertEqual(anchors["P1"]["match"], "MATCH")
        self.assertEqual(result["metadata"]["eligibility"], "ELIGIBLE")
        self.assertEqual(result["content"]["eligibility"], "INELIGIBLE_MISSING_EVIDENCE")
        self.assertEqual(result["content"]["missing"], ["METADATA_IS_NOT_CONTENT:title"])


if __name__ == "__main__":
    unittest.main()
