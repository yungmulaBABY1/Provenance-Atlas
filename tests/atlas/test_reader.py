"""The reader must exercise real content replay, even during check."""
import posixpath
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

from atlas.contract import ContractError, sha256
from atlas.reader.__main__ import OUT, ROOT, render, run
from atlas.reader.receipts import REVISION
from atlas.reader.render import record_key
from atlas.view.audit import load_bundle


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if "id" in fields:
            self.ids.append(fields["id"])
        if "href" in fields:
            self.links.append(fields["href"])


class ReaderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = render(ROOT)

    def test_deterministic(self):
        self.assertEqual(self.pages, render(ROOT))
        for page in self.pages.values():
            self.assertNotIn(b"GENERATED - PROVISIONAL", page)
            self.assertNotIn(b"/stoken/", page.lower())

    def test_offline_navigation(self):
        for name, page in self.pages.items():
            parser = Links()
            parser.feed(page.decode())
            self.assertEqual(len(parser.ids), len(set(parser.ids)), name)
            for href in parser.links:
                if href.startswith("#"):
                    self.assertIn(href[1:], parser.ids)
                else:
                    self.assertIn(posixpath.normpath((Path(name).parent / href).as_posix()), self.pages)

    def test_stale_missing_extra_output_and_no_repair(self):
        with tempfile.TemporaryDirectory() as tmp, patch("atlas.reader.__main__.render", return_value=self.pages):
            root = Path(tmp)
            run("build", root)
            run("check", root)
            path = root / OUT / "power-posing/index.html"
            old = path.read_bytes()
            path.write_bytes(old + b" ")
            with self.assertRaisesRegex(ContractError, "STALE_READER"):
                run("check", root)
            self.assertEqual(path.read_bytes(), old + b" ")
            path.unlink()
            with self.assertRaisesRegex(ContractError, "STALE_READER"):
                run("check", root)
            path.write_bytes(old)
            (root / OUT / "old.html").touch()
            with self.assertRaisesRegex(ContractError, "STALE_READER"):
                run("check", root)

    def refuse_changed_receipt(self, path):
        read = Path.read_bytes
        target = ROOT / path / "records.jsonl"

        def corrupt(p):
            data = read(p)
            return data.replace(b'"id":"', b'"id":"changed-', 1) if p == target else data

        with patch.object(Path, "read_bytes", corrupt):
            with self.assertRaisesRegex(ContractError, "NOT_VERIFIED"):
                render(ROOT)

    def test_corrupt_question_and_ajr_refused(self):
        for path in ("tests/atlas/question/power-posing/receipt", "tests/atlas/challenge/ajr2001/receipt"):
            with self.subTest(path=path):
                self.refuse_changed_receipt(path)

    def test_power_traceability(self):
        page = self.pages["power-posing/index.html"].decode()
        self.assertIn(REVISION, page)
        for path in ("tests/atlas/receipts/power-sources-reviewed",
                     "tests/atlas/claims/receipts/power-posing-reviewed",
                     "tests/atlas/extraction/s2-run1/receipt",
                     "tests/atlas/question/power-posing/receipt"):
            manifest, data, rows = load_bundle(ROOT / path)
            self.assertIn(sha256(manifest), page)
            self.assertIn(sha256(data), page)
            for row, line in zip(rows, data.splitlines(), strict=True):
                self.assertIn('id="' + record_key(row["id"]) + '"', page)
                self.assertIn(sha256(line), page)
        self.assertEqual(page.count('id="r-'), 139)
        for state in ("QUARANTINED", "UNREVIEWED", "UNADJUDICATED", "NOT_CONFIRMED",
                      "INELIGIBLE_MISSING_EVIDENCE", "NORMALIZED_MATCH_ONLY", "MISMATCH",
                      "IMPORTED_UNVERIFIED", "NOT_ESTABLISHED_FOR_THIS_ARTIFACT"):
            self.assertIn(state, page)

    def test_ajr_dissent_and_withholding(self):
        page = self.pages["ajr2001/index.html"].decode()
        self.assertEqual(page.count('id="r-'), 145)
        for state in ("CANNOT_DETERMINE", "CONDITION_MET_WITH_QUALIFICATION", "disputed",
                      "SELF_REPORTED_NOT_INDEPENDENTLY_VERIFIED", "Withheld here", "PASS-WITH-REVIEW"):
            self.assertIn(state, page)


class GraphTests(unittest.TestCase):
    def test_targets_preserve_quarantine_and_unresolved_identity(self):
        page = render(ROOT)["power-posing/index.html"].decode()
        for k in ("F1", "F2"):
            self.assertIn(f'href="#{k}-target">audit target · documented</a><a href="#S1">S1', page)
            item = page.split(f'id="{k}-target"', 1)[1].split("</article>", 1)[0]
            self.assertIn("UNRESOLVED_REQUIRES_REVIEW", item)
            self.assertIn("QUARANTINED", item)
        self.assertEqual(page.count('>cites as evidence · documented</a>'), 7)
        self.assertEqual(page.count('>from paper · documented</a>'), 7)
        self.assertIn('href="#S4-E2-about-S3">describes · documented</a>', page)
        for k in ("S1", "S3"):
            node = page.split(f'id="{k}"', 1)[1].split("</article>", 1)[0]
            self.assertIn("METADATA_ONLY", node)
            self.assertIn("doi:10.", node)
            self.assertNotIn("<blockquote>", node)
            self.assertNotIn('href="#claim"', node)

    def test_unknown_basis_is_not_documented(self):
        from atlas.reader.network import mapping_state
        self.assertEqual(mapping_state({"relation_basis": None}), "unresolved")


class BrowseTests(unittest.TestCase):
    def test_browse_links_to_every_verified_page(self):
        files = render(ROOT)
        index = files.pop("index.html").decode()
        links = Links()
        links.feed(index)
        self.assertCountEqual(links.links, files)
        self.assertIn("AJR 2001", index)
        self.assertIn("Power posing", index)
        for html in files.values():
            self.assertIn(b'href="../index.html"', html)


class ShenTests(unittest.TestCase):
    def test_every_anchor_state_and_withholding(self):
        from collections import Counter
        from atlas.reader.shen import DIRECTORY
        data = render(ROOT)["shen/index.html"].decode()
        _, _, rows = load_bundle(ROOT / DIRECTORY)
        anchors = [a for a in rows if a["type"] == "SourceAnchor"]
        self.assertEqual(len(anchors), 106)
        quotes = Counter()
        for a in anchors:
            body = data.split(f'id="{a["anchor_id"]}"', 1)[1].split("</article>", 1)[0]
            state = a["verification"]["state"]
            self.assertIn(f'<span class="badge">{state}</span>', body)
            if a["kind"] == "QUOTE":
                quotes[state] += 1
                self.assertIn("Quote withheld", body)
                self.assertIn(a["verification"]["quote_sha256"], body)
            else:
                self.assertNotIn("Quote withheld", body)
        self.assertEqual(quotes, {"MATCH": 10, "NORMALIZED_MATCH_ONLY": 53, "MISMATCH": 14})
        self.assertEqual(data.count('id="field-'), 7)
        self.assertNotIn("<blockquote", data)
        self.assertNotIn("diagnostic", data.lower())
        self.assertIn("INSTRUMENT VERSION UNVERIFIED", data)
        self.assertIn("urn:atlas:extraction:shen-claim-map:2", data)
        self.assertNotIn("urn:atlas:extraction:shen-claim-map:1", data)
        self.assertIn("[quotation omitted]", data)

    def test_modified_redaction_is_refused(self):
        read = Path.read_bytes

        def changed(p):
            data = read(p)
            return data + b" " if p.name == "output-redacted.md" and p.parent.name == "shen-run1" else data

        with patch.object(Path, "read_bytes", changed):
            with self.assertRaises(ContractError):
                render(ROOT)
