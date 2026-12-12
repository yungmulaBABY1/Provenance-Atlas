"""Recorded claim extraction (atlas.extraction): M1 Increment B controls.

These check recording: pins, source-light publication, anchor bookkeeping, links,
and the arithmetic of the declared evidence check. They do not check that the
extraction, the paper or any review is correct. Tests needing the private full
output and the source PDF run only when ATLAS_PRIVATE_S2_OUTPUT and
ATLAS_PRIVATE_S2_PDF point at them; CI does not have them.
"""

import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from atlas.contract import ContractError, canonical, load_json, normalize, sha256  # noqa: E402
from atlas.extraction import anchors, output, stats  # noqa: E402
from atlas.extraction import local  # noqa: E402
from atlas.extraction.build import build, check_public_files, jsonl, replay, validate  # noqa: E402

RUN = ROOT / "tests/atlas/extraction/s2-run1"
CONTEXT = json.loads((RUN / "context.json").read_text(encoding="utf-8"))
RECEIPT = RUN / "receipt"
RID = CONTEXT["run"]["id"]


def of_type(bundle, kind):
    return [r for r in bundle["records"] if r["type"] == kind]


def one(bundle, kind):
    items = of_type(bundle, kind)
    assert len(items) == 1, kind
    return items[0]


class CommittedRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = build(copy.deepcopy(CONTEXT), ROOT)

    def test_receipt_replays_at_content_level(self):
        result = replay((RECEIPT / "manifest.json").read_bytes(), (RECEIPT / "records.jsonl").read_bytes(),
                        ROOT, "content")
        self.assertEqual(result["replay"], "PASS")

    def test_run_facts_keep_their_basis(self):
        run = one(self.bundle, "ExtractionRun")
        self.assertEqual((run["runner"]["basis"], run["runner"]["verification"]), ("OPERATOR_STATED", "NOT_ESTABLISHED"))
        self.assertEqual(run["preflight"]["run_disposition"], "INSTRUMENT VERSION UNVERIFIED")
        self.assertIn("attestation, not a verification", run["preflight"]["note"])
        self.assertEqual(run["exposure"]["independence"], "NOT_ESTABLISHED")
        self.assertIn("PRIVATE", run["output"]["retention"])

    def test_claim_map_has_all_seven_rows_with_label_deviations_recorded(self):
        cmap = one(self.bundle, "ExtractedClaimMap")
        self.assertEqual(cmap["fields_present"], ["1", "2", "3", "4", "5A", "5B", "6"])
        self.assertTrue(cmap["producer"]["claim_extraction_output"])
        self.assertEqual({f: r["label_status"] for f, r in cmap["fields"].items() if r["label_status"] != "EXACT"},
                         {"5A": "SHORTENED", "5B": "SHORTENED"})
        self.assertEqual(cmap["claim_inventory"], "PRESENT")

    def test_field_6_restatements_are_compared_not_merged(self):
        results = {c["id"].split("/compare/")[1]: c["result"] for c in of_type(self.bundle, "TextComparison")}
        self.assertEqual(results, {"field-6-section~field-6-table-cell": "MISMATCH",
                                   "field-6-section~summary-claim-under-audit": "MISMATCH"})

    def test_anchor_bookkeeping(self):
        run = one(self.bundle, "ExtractionRun")
        self.assertEqual(run["counts"]["by_state"], {"ABSENCE": 5, "MATCH": 8, "MISMATCH": 4,
                                                     "NORMALIZED_MATCH_ONLY": 36, "RECONSTRUCTION": 1, "SAME_AS": 6})
        located = [a for a in of_type(self.bundle, "SourceAnchor") if a["verification"].get("found_page")]
        self.assertEqual(len(located), 44)
        self.assertTrue(all(a["verification"]["page_consistent"] for a in located))
        mismatched = sorted(a["anchor_id"] for a in of_type(self.bundle, "SourceAnchor")
                            if a["verification"].get("state") == "MISMATCH")
        self.assertEqual(mismatched, ["A1.2", "A1.4", "A2.11", "A2.8"])
        for a in of_type(self.bundle, "SourceAnchor"):
            if a["verification"].get("state") == "MISMATCH":
                self.assertTrue(a["verification"]["diagnostic"]["basis"].startswith("DIAGNOSTIC_ONLY"))
                self.assertIsNone(a["verification"]["extraction_span"])

    def test_source_light_publication(self):
        text = (RUN / "output-redacted.md").read_text(encoding="utf-8")
        parsed = output.parse(text)
        published = sorted(a["id"] for a in parsed["anchors"] if a["quote"])
        withheld = [a for a in parsed["anchors"] if a["withheld"]]
        self.assertEqual(published, ["A2.10", "A2.2", "A2.3", "A2.6", "A2.7"])
        self.assertEqual(len(withheld), 43)
        self.assertEqual(check_public_files(copy.deepcopy(CONTEXT), ROOT)["published_quotes_rechecked"], 5)

    def test_passage_links_preserve_review_disagreement(self):
        links = of_type(self.bundle, "PassageLink")
        self.assertEqual(sorted(l["id"].split("/passage-link/")[1] for l in links),
                         ["A2.10~S2-E2", "A2.2~S2-E2", "A2.6~S2-E3", "A2.7~S2-E3"])
        for link in links:
            self.assertEqual(link["relation"], "ANCHOR_WITHIN_IMPORTED_PASSAGE")
            self.assertIn("says nothing about support", link["relation_basis"])
            self.assertEqual(sorted(r["disposition"] for r in link["reviews"]), ["SUPPORTS", "SUPPORTS_WITH_QUALIFICATION"])
            self.assertTrue(all(r["human_adjudication"] == "NOT_RECORDED" for r in link["reviews"]))

    def test_historical_map_is_a_different_target_and_unchanged(self):
        cross = one(self.bundle, "CrossMapAlignment")
        self.assertEqual((cross["relation"], cross["claim_identity"]), ("DIFFERENT_TARGET_WORKS", "NOT_THE_SAME_AUDIT_TARGET"))
        self.assertEqual(cross["historical_target_work_id"], "doi:10.1177/0956797610383437")
        pin = CONTEXT["links"]["provisional_map_bundle"]["records"]
        self.assertEqual(sha256((ROOT / pin["path"]).read_bytes()), pin["sha256"])

    def test_evidence_check_on_the_designated_claim(self):
        check = one(self.bundle, "EvidenceCheck")
        self.assertEqual(check["result"], "CONSISTENT")
        subs = {s["sub_check"]: s for s in check["detail"]["sub_checks"]}
        self.assertEqual({k: v["result"] for k, v in subs.items()},
                         {"TRANSCRIPTION": "CONSISTENT", "P_FROM_T": "CONSISTENT", "T_FROM_CI": "CONSISTENT"})
        self.assertEqual(subs["P_FROM_T"]["df"], 196)
        self.assertEqual(check["target_statement_id"], one(self.bundle, "ExtractedClaimMap")["designated_field_6_id"])
        self.assertIn("does not reanalyse data", check["scope"])

    def test_cli_show_verified_and_refuses_tampering(self):
        def cli(*args):
            return subprocess.run([sys.executable, "-m", "atlas.extraction", "show", *args], cwd=ROOT,
                                  capture_output=True, text=True)
        shown = cli(str(RECEIPT / "records.jsonl"))
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertTrue(shown.stdout.startswith("VERIFIED RENDERING"))
        records = [load_json(l) for l in (RECEIPT / "records.jsonl").read_bytes().splitlines()]
        next(r for r in records if r["type"] == "EvidenceCheck")["detail"]["not_checked"] = []
        manifest = next(r for r in records if r["type"] == "ExtractionManifest")
        manifest["records_before_manifest_sha256"] = sha256(jsonl([r for r in records if r is not manifest]))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "records.jsonl"
            path.write_bytes(jsonl(records))
            refused = cli(str(path))
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn("NOT_VERIFIED", refused.stderr)
            self.assertEqual(refused.stdout, "")
            unverified = cli(str(path), "--unverified")
            self.assertTrue(unverified.stdout.startswith("=" * 10))
            self.assertIn("UNVERIFIED RENDERING OF STORED ASSERTIONS", unverified.stdout.split("\n")[1])


class PublicStageMutationTests(unittest.TestCase):
    """Copies of the committed files in a temp tree, edited and re-pinned."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        paths = [CONTEXT["run"]["method"]["instrument"]["path"], CONTEXT["run"]["method"]["run_prompt"]["path"],
                 CONTEXT["source"]["sources_json"]["path"], CONTEXT["public"]["anchor_verification"]["path"],
                 CONTEXT["public"]["redacted_output"]["path"],
                 *[e["path"] for e in CONTEXT["public"]["evidence_excerpts"]]]
        for bundle in CONTEXT["links"].values():
            paths += [bundle["manifest"]["path"], bundle["records"]["path"]]
        for path in paths:
            dest = self.root / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, dest)
        self.ctx = copy.deepcopy(CONTEXT)

    def av(self):
        return load_json((self.root / self.ctx["public"]["anchor_verification"]["path"]).read_bytes())

    def write_av(self, av):
        path = self.root / self.ctx["public"]["anchor_verification"]["path"]
        path.write_bytes((canonical(av) + "\n").encode("utf-8"))
        self.ctx["public"]["anchor_verification"]["sha256"] = sha256(path.read_bytes())

    def edit_redacted(self, old, new, repin_av=True):
        path = self.root / self.ctx["public"]["redacted_output"]["path"]
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text.count(old), 1, old)
        path.write_text(text.replace(old, new), encoding="utf-8")
        self.ctx["public"]["redacted_output"]["sha256"] = sha256(path.read_bytes())
        if repin_av:
            av = self.av()
            av["redacted_output_sha256"] = self.ctx["public"]["redacted_output"]["sha256"]
            self.write_av(av)

    def edit_excerpt(self, old, new):
        entry = self.ctx["public"]["evidence_excerpts"][0]
        path = self.root / entry["path"]
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text.count(old), 1, old)
        text = text.replace(old, new)
        path.write_text(text, encoding="utf-8")
        entry["sha256"] = sha256(path.read_bytes())
        av = self.av()
        excerpt = next(e for e in av["public_excerpts"] if e["id"] == f"evidence:{entry['anchor_id']}")
        excerpt["sha256"], excerpt["end"] = entry["sha256"], excerpt["start"] + len(text)
        self.write_av(av)

    def test_redacted_output_change_without_repin_is_rejected(self):
        self.edit_redacted("p = .162, Cohen's d = −0.200).\n\n- **Target type", "p = .062, Cohen's d = −0.200).\n\n- **Target type",
                           repin_av=False)
        with self.assertRaisesRegex(ContractError, "ANCHOR_VERIFICATION_PIN_MISMATCH"):
            build(self.ctx, self.root)

    def test_misreported_claim_statistic_fails_transcription(self):
        self.edit_redacted("p = .162, Cohen's d = −0.200).\n\n- **Target type", "p = .062, Cohen's d = −0.200).\n\n- **Target type")
        check = one(build(self.ctx, self.root), "EvidenceCheck")
        self.assertEqual(check["result"], "INCONSISTENT")
        rows = {r["statistic"]: r["result"] for r in check["detail"]["sub_checks"][0]["rows"]}
        self.assertEqual(rows["p"], "DIFFERENT")
        self.assertEqual({k for k, v in rows.items() if v != "SAME"}, {"p"})

    def test_internally_inconsistent_source_numbers_fail(self):
        self.edit_excerpt("t(196) = −1.405, p = .162", "t(196) = −1.405, p = .062")
        self.edit_redacted("p = .162, Cohen's d = −0.200).\n\n- **Target type", "p = .062, Cohen's d = −0.200).\n\n- **Target type")
        av = self.av()
        a23 = next(a for a in av["anchors"] if a["id"] == "A2.3")
        a23["published_verbatim"], a23["within_public_excerpts"] = False, []
        self.write_av(av)
        quote = output.parse((self.root / self.ctx["public"]["redacted_output"]["path"]).read_text())["anchors"]
        line = next(a for a in quote if a["id"] == "A2.3")["quote"]["text"]
        self.edit_redacted("> " + line, output.withheld_line(line))
        av = self.av()
        a23 = next(a for a in av["anchors"] if a["id"] == "A2.3")
        a23["match"]["quote_sha256"] = sha256(line.encode("utf-8"))
        self.write_av(av)
        check = one(build(self.ctx, self.root), "EvidenceCheck")
        subs = {s["sub_check"]: s["result"] for s in check["detail"]["sub_checks"]}
        self.assertEqual(subs, {"TRANSCRIPTION": "CONSISTENT", "P_FROM_T": "INCONSISTENT", "T_FROM_CI": "CONSISTENT"})
        self.assertEqual(check["result"], "INCONSISTENT")

    def test_withheld_placeholder_hash_must_match(self):
        av = self.av()
        target = next(a for a in av["anchors"] if a["match"] and not a["published_verbatim"])
        target["match"]["quote_sha256"] = "0" * 64
        self.write_av(av)
        with self.assertRaisesRegex(ContractError, "WITHHELD_QUOTE_MISMATCH"):
            build(self.ctx, self.root)

    def test_published_quote_must_be_the_recorded_quote(self):
        self.edit_redacted("> However, we found no significant effect", "> However, we found no effect")
        with self.assertRaisesRegex(ContractError, "PUBLISHED_QUOTE_MISMATCH"):
            build(self.ctx, self.root)

    def test_published_quote_must_lie_in_the_excerpt_it_names(self):
        av = self.av()
        next(a for a in av["anchors"] if a["id"] == "A2.2")["within_public_excerpts"] = ["S2-E3"]
        self.write_av(av)
        with self.assertRaisesRegex(ContractError, "PUBLISHED_QUOTE_NOT_IN_EXCERPT"):
            build(self.ctx, self.root)

    def test_pinned_provisional_map_cannot_change(self):
        path = self.root / self.ctx["links"]["provisional_map_bundle"]["records"]["path"]
        path.write_bytes(path.read_bytes().replace(b"MISMATCH", b"MATCH", 1))
        with self.assertRaisesRegex(ContractError, "INPUT_HASH_MISMATCH"):
            build(self.ctx, self.root)


class TamperTests(unittest.TestCase):
    def setUp(self):
        self.bundle = build(copy.deepcopy(CONTEXT), ROOT)

    def tampered(self, change):
        records = json.loads(json.dumps(self.bundle["records"]))
        change(records)
        return records

    def test_same_claim_across_different_works_is_rejected(self):
        def change(records):
            next(r for r in records if r["type"] == "CrossMapAlignment")["claim_identity"] = "SAME_TEXT"
        with self.assertRaisesRegex(ContractError, "UNSUPPORTED_IDENTITY"):
            validate(self.tampered(change), self.bundle["external_ids"])

    def test_check_on_unusable_statement_is_rejected(self):
        def change(records):
            next(r for r in records if r["type"] == "FieldStatement" and r["role"] == "FIELD_6_SECTION")["status"] = "NOT_USABLE"
        with self.assertRaisesRegex(ContractError, "INELIGIBLE_CHECK_TARGET"):
            validate(self.tampered(change), self.bundle["external_ids"])

    def test_consistent_relabel_fails_replay(self):
        def change(records):
            next(r for r in records if r["type"] == "EvidenceCheck")["result"] = "INCONSISTENT"
        records = self.tampered(change)
        manifest = next(r for r in records if r["type"] == "ExtractionManifest")
        manifest["records_before_manifest_sha256"] = sha256(jsonl([r for r in records if r is not manifest]))
        validate(records, self.bundle["external_ids"])
        with self.assertRaisesRegex(ContractError, "REPLAY_MISMATCH"):
            replay((canonical(manifest) + "\n").encode("utf-8"), jsonl(records), ROOT, "content")


class MatcherTests(unittest.TestCase):
    TEXT = "Alpha beta\ngamma delta.\fSecond page: power-­posing works here.\nEnd. Alpha beta gamma."

    def match(self, quote):
        return anchors.match(quote, self.TEXT, anchors.NormalizedIndex(self.TEXT))

    def test_exact_normalized_mismatch(self):
        self.assertEqual(self.match("Second page")["state"], "MATCH")
        result = self.match("beta gamma delta.")
        self.assertEqual((result["state"], result["location"]), ("NORMALIZED_MATCH_ONLY", "UNIQUE"))
        start, end = result["extraction_span"]
        self.assertEqual(normalize(self.TEXT[start:end]), "beta gamma delta.")
        missing = self.match("power-posing works")
        self.assertEqual(missing["state"], "MISMATCH")
        codes = [d["extraction"].get("code_points") for d in missing["diagnostic"]["first_differences"]]
        self.assertIn(["U+00AD"], codes)

    def test_pages_and_ambiguity(self):
        self.assertEqual(self.match("Second page")["found_page"], 2)
        self.assertEqual(self.match("Alpha beta gamma")["found_page"], 2)
        ambiguous = self.match("Alpha beta")
        self.assertEqual((ambiguous["location"], ambiguous["extraction_span"]), ("AMBIGUOUS_MULTIPLE_OCCURRENCES", None))

    def test_non_nfc_extraction_is_refused(self):
        with self.assertRaises(ValueError):
            anchors.NormalizedIndex("é")


class OutputParserTests(unittest.TestCase):
    def test_redaction_round_trip(self):
        text = ("## SOURCE ANCHORS\n\n**A1.1** · x · p. 1, Method\n> quoted one\n\n"
                "**A1.2** · y · p. 2, Results\n> quoted two\n\n## READ RECORD\n")
        redacted = output.redact(text, {"A1.2"})
        parsed = output.parse(redacted)["anchors"]
        self.assertEqual(parsed[0]["withheld"]["quote_sha256"], sha256(b"quoted one"))
        self.assertEqual(parsed[1]["quote"]["text"], "quoted two")
        self.assertNotIn("quoted one", redacted)

    def test_anchor_kinds_and_duplicates(self):
        text = ("## SOURCE ANCHORS\n\n**A1.1** · gone · no passage. Absence finding.\n"
                "**A3.1** · author reconstruction from Field 1.\n**A6.1** · same passage as A2.3.\n"
                "**A6.1** · same passage as A2.4.\n\n## READ RECORD\n")
        parsed = output.parse(text)
        self.assertEqual([a["kind"] for a in parsed["anchors"]], ["ABSENCE", "RECONSTRUCTION", "SAME_AS", "DUPLICATE_ID"])
        self.assertIn("DUPLICATE_ANCHOR_ID", {i["code"] for i in parsed["issues"]})

    def test_table_label_status(self):
        text = "| 5A. Within-source | x | y |\n| 6. Claim under audit | c | s |\n| 2. Strongest | z | w |\n"
        table = output.parse(text)["table"]
        self.assertEqual({f: r["label_status"] for f, r in table.items()},
                         {"5A": "SHORTENED", "6": "EXACT", "2": "DIFFERENT"})


class StatsTests(unittest.TestCase):
    # Reference values from scipy.stats (1.18.1), recorded here so CI needs no scipy.
    P = [(1.405, 196, 0.16160420036488735), (2.0, 10, 0.07338803477074037), (0.5, 3, 0.651447964848151),
         (3.2, 1, 0.19282249595845916), (4.5, 30, 9.519359392112443e-05), (2.399, 193, 0.017391551162534293)]
    CRIT = [(1, 12.706204736174694), (10, 2.228138851986274), (196, 1.9721412216620415)]

    def test_t_distribution_matches_reference(self):
        for t, df, p in self.P:
            self.assertAlmostEqual(stats.p_two_tailed(t, df), p, delta=1e-10 * max(1, p) + 1e-15)
        for df, crit in self.CRIT:
            self.assertAlmostEqual(stats.t_critical(df), crit, places=9)

    def test_extract_forms_and_ambiguity(self):
        short = stats.extract("(mean difference = −4.077, 95% CI [−9.801, 1.647], t(196) = −1.405, p = .162, d = −0.200)")
        self.assertEqual(short["ci"]["lower"]["reported"], "−9.801")
        self.assertEqual(short["t"]["df"], 196)
        two = stats.extract("t(198) = −1.245, p = .215 and t(196) = −1.405, p = .162")
        self.assertEqual(two["t"]["status"], "AMBIGUOUS")

    def test_interval_logic(self):
        clean = "mean difference = −4.077, 95% CI = [−9.801, 1.647]), t(196) = −1.405, p = .162, d = −0.200"
        self.assertEqual(stats.check(clean, clean)["result"], "CONSISTENT")
        shifted = clean.replace("[−9.801, 1.647]", "[−9.801, 2.647]")
        self.assertEqual(stats.t_from_ci(stats.extract(shifted))["result"], "INCONSISTENT")


@unittest.skipUnless(os.environ.get("ATLAS_PRIVATE_S2_OUTPUT") and os.environ.get("ATLAS_PRIVATE_S2_PDF"),
                     "private inputs not available (full output and source PDF are not redistributed)")
class LocalStageTests(unittest.TestCase):
    def test_local_verify_reproduces_committed_public_files(self):
        result = local.verify(copy.deepcopy(CONTEXT), ROOT,
                              Path(os.environ["ATLAS_PRIVATE_S2_OUTPUT"]).read_bytes(),
                              Path(os.environ["ATLAS_PRIVATE_S2_PDF"]).read_bytes())
        self.assertEqual(result["local_verify"], "PASS")



# ---------------------------------------------------------------------------
# Optional links / evidence check (handoff section 6) and the local-stage gate
# (handoff Amendment 2), with the S2 regeneration check (Amendment 1).

SHEN = ROOT / "tests/atlas/extraction/shen-run1"
SHEN_CONTEXT = json.loads((SHEN / "context.json").read_text(encoding="utf-8"))
HISTORICAL_S2 = RUN / "historical-6c615bc"


class OptionalLinksTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = build(copy.deepcopy(SHEN_CONTEXT), ROOT)

    def test_shen_receipt_replays_at_content_level(self):
        receipt = SHEN / "receipt"
        result = replay((receipt / "manifest.json").read_bytes(), (receipt / "records.jsonl").read_bytes(),
                        ROOT, "content")
        self.assertEqual(result["replay"], "PASS")

    def test_declared_absences_produce_no_link_or_check_records(self):
        for kind in ("PassageLink", "CrossMapAlignment", "EvidenceCheck"):
            self.assertEqual(of_type(self.bundle, kind), [], kind)
        run = one(self.bundle, "ExtractionRun")
        self.assertEqual(run["refs"], [f"{run['id']}/claim-map"])
        self.assertEqual(run["counts"]["passage_links"], 0)
        context = self.bundle["manifest"]["input_context"]
        self.assertEqual({k: v["status"] for k, v in context["links"].items()},
                         {"import_bundle": "NOT_LINKED", "provisional_map_bundle": "NOT_APPLICABLE"})
        self.assertEqual(context["evidence_check"]["status"], "NOT_RUN")
        declared = [r["path"] for r in self.bundle["manifest"]["declared_input_receipts"]]
        self.assertFalse(any("receipts/" in p or "claims/" in p for p in declared), declared)
        self.assertEqual(self.bundle["external_ids"], set())

    def test_shen_field_6_has_no_statistic_the_check_can_use(self):
        designated = next(r for r in of_type(self.bundle, "FieldStatement") if r["role"] == "FIELD_6_SECTION")
        found = {k for k, v in stats.extract(designated["text"]).items() if v["status"] == "FOUND"}
        self.assertNotIn("t", found)
        self.assertNotIn("ci", found)

    def bad(self, change, pattern, base=None):
        ctx = copy.deepcopy(base or SHEN_CONTEXT)
        change(ctx)
        with self.assertRaisesRegex(ContractError, pattern):
            build(ctx, ROOT)

    def test_absence_must_be_declared_exactly(self):
        self.bad(lambda c: c["links"].pop("import_bundle"), "INVALID_CONTRACT")
        self.bad(lambda c: c["links"]["import_bundle"].update(status="NOT_APPLICABLE"), "INVALID_ABSENCE")
        self.bad(lambda c: c["links"]["provisional_map_bundle"].update(status="NOT_LINKED"), "INVALID_ABSENCE")
        self.bad(lambda c: c["links"]["import_bundle"].update(reason="  "), "INVALID_ABSENCE")
        self.bad(lambda c: c["links"]["import_bundle"].update(extra="x"), "INVALID_ABSENCE")
        self.bad(lambda c: c["evidence_check"].pop("reason"), "INVALID_ABSENCE")
        self.bad(lambda c: c["evidence_check"].update(status="SKIPPED"), "INVALID_ABSENCE")

    def test_provisional_map_without_its_import_is_rejected(self):
        def change(c):
            c["links"]["import_bundle"] = {"status": "NOT_LINKED", "reason": "test"}
        self.bad(change, "needs the import bundle", base=CONTEXT)

    def test_s2_check_declared_not_run_drops_only_the_check(self):
        ctx = copy.deepcopy(CONTEXT)
        ctx["evidence_check"] = {"status": "NOT_RUN", "reason": "test"}
        bundle = build(ctx, ROOT)
        self.assertEqual(of_type(bundle, "EvidenceCheck"), [])
        self.assertEqual(len(of_type(bundle, "CrossMapAlignment")), 1)
        self.assertEqual(len(of_type(bundle, "PassageLink")), len(of_type(self.s2, "PassageLink")))
        self.assertGreater(len(of_type(bundle, "PassageLink")), 0)

    @property
    def s2(self):
        return build(copy.deepcopy(CONTEXT), ROOT)


class S2RegenerationTests(unittest.TestCase):
    """Amendment 1: the S2 receipt was regenerated; only the manifest's code hashes may differ."""

    def lines(self, directory):
        return {load_json(l)["id"]: l for l in (directory / "records.jsonl").read_bytes().splitlines() if l.strip()}

    def test_only_manifest_code_hashes_differ_from_the_historical_copy(self):
        old, new = self.lines(HISTORICAL_S2), self.lines(RECEIPT)
        self.assertEqual(old.keys(), new.keys())
        manifest_id = f"{RID}/manifest"
        self.assertEqual([i for i in old if old[i] != new[i]], [manifest_id])
        for path in (None, "manifest.json"):
            a = load_json(old[manifest_id]) if path is None else load_json((HISTORICAL_S2 / path).read_bytes())
            b = load_json(new[manifest_id]) if path is None else load_json((RECEIPT / path).read_bytes())
            self.assertNotEqual(a["executor"]["code_sha256"], b["executor"]["code_sha256"])
            a["executor"].pop("code_sha256")
            b["executor"].pop("code_sha256")
            self.assertEqual(a, b)

    def test_historical_copy_is_outside_the_ci_receipt_glob(self):
        self.assertNotEqual(HISTORICAL_S2.name, "receipt")
        self.assertTrue((HISTORICAL_S2 / "manifest.json").is_file())


RUN1_STYLE = ("=================================================================\nSOURCE ANCHORS\n"
              "=================================================================\n\n"
              "1.  Data source: p.5, Data\n    \"A quoted passage of the paper.\"\n")
MARKDOWN_STYLE = ("## SOURCE ANCHORS\n\n**A1.1** · A statement · p. 1, Intro\n"
                  "> A quoted passage of the paper.\n\n## READ RECORD\n\nnone\n")


def produced_for(text, redact=True):
    parsed = output.parse(text)
    anchors_ = [{"id": a["id"]} for a in parsed["anchors"]]
    redacted = output.redact(text, set()) if redact else text
    return {"anchor_verification": (canonical({"anchors": anchors_}) + "\n").encode("utf-8"),
            "redacted_output": redacted.encode("utf-8"), "evidence_files": {}}


class LocalGateTests(unittest.TestCase):
    def setUp(self):
        from atlas.extraction.__main__ import check_local_gate
        self.gate = check_local_gate

    def test_run_1_style_output_is_refused(self):
        with self.assertRaisesRegex(ContractError, "SOURCE_ANCHORS_MISSING, ZERO_ANCHORS, REDACTED_EQUALS_FULL"):
            self.gate(RUN1_STYLE.encode("utf-8"), produced_for(RUN1_STYLE))

    def test_markdown_anchor_output_passes(self):
        self.gate(MARKDOWN_STYLE.encode("utf-8"), produced_for(MARKDOWN_STYLE))

    def test_unredacted_output_is_refused_even_with_anchors(self):
        with self.assertRaisesRegex(ContractError, "REDACTED_EQUALS_FULL"):
            self.gate(MARKDOWN_STYLE.encode("utf-8"), produced_for(MARKDOWN_STYLE, redact=False))

    def test_zero_anchors_is_refused(self):
        text = "## SOURCE ANCHORS\n\nNo entries.\n"
        with self.assertRaisesRegex(ContractError, "ZERO_ANCHORS"):
            self.gate(text.encode("utf-8"), produced_for(text))

    def test_cli_refuses_run_1_style_before_writing_or_comparing(self):
        from unittest import mock
        from atlas.extraction import __main__ as cli
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            ctx_path, out_path = root / "context.json", root / "full-output.md"
            ctx_path.write_text(json.dumps(SHEN_CONTEXT), encoding="utf-8")
            out_path.write_text(RUN1_STYLE, encoding="utf-8")
            for command in ("local", "local-verify"):
                with mock.patch.object(local, "produce", return_value=produced_for(RUN1_STYLE)), \
                        mock.patch.object(local, "write") as write, mock.patch.object(local, "verify") as verify:
                    code = cli.main([command, str(ctx_path), "--output", str(out_path), "--pdf", str(out_path),
                                     "--root", str(root)])
                self.assertEqual(code, 2, command)
                write.assert_not_called()
                verify.assert_not_called()
            self.assertEqual(sorted(p.name for p in root.iterdir()), ["context.json", "full-output.md"])


class SourceOverlapTests(unittest.TestCase):
    """Scoped refusal: block quotes and SOURCE ANCHORS lines (locator excluded); the rest is metrics."""

    SRC = ("Mu lambda sigma tau upsilon phi chi psi omega alpha beta gamma delta epsilon zeta eta theta iota kappa "
           "nu xi omicron pi rho 0123456789 end of the invented source text.")
    EXTRACTION = "Preamble that is not copied. " + SRC + "\n\fAnother page entirely different."

    def overlap(self, redacted, excerpts=()):
        from atlas.extraction.__main__ import source_overlap
        return source_overlap(redacted, self.EXTRACTION, list(excerpts))

    def section(self, *lines):
        return "## ANALYSIS\n\nplain\n\n## SOURCE ANCHORS\n\n" + "\n".join(lines) + "\n\n## READ RECORD\n"

    def test_block_quote_boundary_59_and_60(self):
        for n, refused in ((59, False), (60, True)):
            with self.subTest(n=n):
                result = self.overlap(self.section("> Z" + self.SRC[:n] + "Y"))
                self.assertEqual(len(result["in_scope"]), 1 if refused else 0)
                if refused:
                    self.assertEqual((result["in_scope"][0]["chars"], result["in_scope"][0]["where"]),
                                     (60, "SOURCE_ANCHORS"))

    def test_block_quote_outside_the_section_is_still_in_scope(self):
        result = self.overlap("## ANALYSIS\n\n> Z" + self.SRC[:80] + "Y\n")
        self.assertEqual([(s["where"], s["chars"]) for s in result["in_scope"]], [("BLOCK_QUOTE", 80)])

    def test_marker_and_whitespace_normalisation(self):
        wrapped = self.SRC[:70].replace(" ", "  \t ", 20)
        self.assertEqual(self.overlap(self.section("> Z" + wrapped + "Y"))["in_scope"][0]["chars"], 70)
        self.assertEqual(self.overlap(self.section("> " + self.SRC[:59]))["in_scope"], [])

    def test_statement_part_of_a_head_line_is_refused(self):
        result = self.overlap(self.section("**A1.1** · Z" + self.SRC[:60] + "Y · p. 3, Intro"))
        self.assertEqual(len(result["in_scope"]), 1)
        self.assertEqual(result["locators"]["count"], 0)

    def test_locator_is_excluded_and_recorded_as_a_metric(self):
        for n, count in ((59, 0), (60, 1), (75, 1)):
            with self.subTest(n=n):
                result = self.overlap(self.section(f"**A1.1** · short statement · p. 3, Z{self.SRC[:n]}Y"))
                self.assertEqual(result["in_scope"], [])
                self.assertEqual(result["locators"]["count"], count)
                self.assertEqual(result["locators"]["longest"], n if count else 0)
        self.assertEqual(self.overlap(self.section("**A1.1** · s · p. 3, " + self.SRC[:75]))["outside_scope"]["count"], 0)

    def test_only_the_parsed_locator_is_excluded(self):
        # the last part is not a page locator, so the parser has no locator and nothing is stripped
        result = self.overlap(self.section("**A1.1** · short statement · Z" + self.SRC[:70] + "Y"))
        self.assertEqual(len(result["in_scope"]), 1)
        # a locator that is not last is not stripped either
        result = self.overlap(self.section("**A1.1** · p. 3, Z" + self.SRC[:70] + "Y · see A1.2"))
        self.assertEqual(len(result["in_scope"]), 1)

    def test_public_excerpt_excuses_a_quote_but_not_other_text(self):
        excerpt = self.SRC[:100]
        self.assertEqual(self.overlap(self.section("> " + self.SRC[10:90]), [excerpt])["in_scope"], [])
        self.assertEqual(len(self.overlap(self.section("> " + self.SRC[10:90]))["in_scope"]), 1)

    def test_other_overlap_is_a_metric_not_a_refusal(self):
        redacted = ("## ANALYSIS\n\nThe paper says: Z" + self.SRC[:70] + "Y and also\nW" + self.SRC[40:130] + "V.\n\n"
                    "## SOURCE ANCHORS\n\n**A1.1** · fine · p. 1, Intro\n> [QUOTE WITHHELD: source-light; sha256 "
                    + "0" * 64 + "; 10 chars]\n")
        result = self.overlap(redacted)
        self.assertEqual(result["in_scope"], [])
        # the two lines are one stretch, joined by a space; the copied runs are 70 and 90 characters
        self.assertEqual(result["outside_scope"], {"count": 2, "total_chars": 160, "longest": 90})
        self.assertEqual(result["locators"], {"count": 0, "total_chars": 0, "longest": 0})

    def run_cli(self, command, redacted):
        from unittest import mock
        from atlas.extraction import __main__ as cli
        av = {"anchors": [{"id": "A1.1"}], "public_excerpts": []}
        produced = {"anchor_verification": (canonical(av) + "\n").encode("utf-8"),
                    "redacted_output": redacted.encode("utf-8"), "evidence_files": {}}
        full = "## SOURCE ANCHORS\n\n**A1.1** · x · p. 1, y\n> full quote\n".encode("utf-8")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("context.json", "out.md", "doc.pdf"):
                (root / name).write_bytes(json.dumps(SHEN_CONTEXT).encode() if name == "context.json" else full)
            argv = [command, str(root / "context.json"), "--output", str(root / "out.md"),
                    "--pdf", str(root / "doc.pdf"), "--root", str(root)]
            with mock.patch.object(local, "produce", return_value=produced), \
                    mock.patch.object(local, "run_pdftotext", return_value=self.EXTRACTION), \
                    mock.patch.object(local, "write", return_value={}) as write, \
                    mock.patch.object(local, "verify", return_value={"local_verify": "PASS"}) as verify:
                code = cli.main(argv)
        return code, write, verify

    def test_cli_refuses_source_text_in_a_quote_before_writing(self):
        for command in ("local", "local-verify"):
            code, write, verify = self.run_cli(command, self.section("**A1.1** · x · p. 1, y", "> Z" + self.SRC[:60] + "Y"))
            self.assertEqual(code, 2, command)
            write.assert_not_called()
            verify.assert_not_called()

    def test_cli_reports_metrics_and_proceeds_when_only_out_of_scope_overlap(self):
        import contextlib, io
        redacted = ("## ANALYSIS\n\nZ" + self.SRC[:80] + "Y\n\n## SOURCE ANCHORS\n\n"
                    "**A1.1** · x · p. 1, Z" + self.SRC[:70] + "Y\n")
        for command, expect in (("local", write_called), ("local-verify", verify_called)):
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code, write, verify = self.run_cli(command, redacted)
            self.assertEqual(code, 0, command)
            expect(write, verify)
            reported = json.loads(buffer.getvalue())["source_overlap_metrics_not_refused"]
            self.assertEqual(reported["inline"], {"count": 1, "total_chars": 80, "longest": 80})
            self.assertEqual(reported["locators"], {"count": 1, "total_chars": 70, "longest": 70})


def write_called(write, verify):
    write.assert_called_once()
    verify.assert_not_called()


def verify_called(write, verify):
    verify.assert_called_once()
    write.assert_not_called()


class CommittedOverlapMetricsTests(unittest.TestCase):
    def test_gate_is_in_the_cli_not_in_local(self):
        import inspect
        self.assertNotIn("check_local_gate", inspect.getsource(local))
        self.assertNotIn("source_overlap", inspect.getsource(local))

if __name__ == "__main__":
    unittest.main()
