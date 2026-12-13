"""atlas.runner check and plan: the private anchor check after a run, and plan creation. No network."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import unittest
from unittest import mock

from atlas.contract import ContractError, load_json, sha256
from atlas.extraction import local
from atlas.runner import plan as planmod
from atlas.runner.__main__ import main
from atlas.runner.check import check_run

from test_runner import Fixture, Transport, stream

QUOTE = "A quoted passage of the paper."
GOOD = ("## 1. WHAT WAS LITERALLY MEASURED\n\nok\n\n## SOURCE ANCHORS\n\n"
        f"**A1.1** · A statement · p. 1, Intro\n> {QUOTE}\n\n## READ RECORD\n\nnone\n")
RUN1_STYLE = ("SOURCE ANCHORS\n\n1.  Data source: p.5, Data\n    \"" + QUOTE + "\"\n")
EXTRACTION = f"Title line\n{QUOTE}\nMore text on page one.\n\f"
TOOL = "pdftotext version 0.0-test"


def tiny_pdf(text: str) -> bytes:
    """A one-page PDF with one line of Helvetica text (built by hand; offsets computed)."""
    stream_ = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode("latin-1")
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>",
               b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
               b"/Resources << /Font << /F1 5 0 R >> >> >>",
               b"<< /Length " + str(len(stream_)).encode() + b" >>\nstream\n" + stream_ + b"\nendstream",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    out, offsets = bytearray(b"%PDF-1.4\n"), []
    for i, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
    out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


class CheckFixture(Fixture):
    def complete_run(self, text: str):
        receipt = self.run_plan(Transport((200, stream(text=text))))
        self.assertEqual(receipt["status"], "COMPLETE")
        return receipt

    def check(self, **kw):
        with mock.patch.object(local, "run_pdftotext", return_value=EXTRACTION):
            return check_run(self.out, self.pdf, tool=lambda: TOOL, **kw)


class CheckRuns(CheckFixture):
    def test_pass_writes_redacted_copy_without_the_quote(self):
        self.complete_run(GOOD)
        result = self.check()
        self.assertEqual(result["status"], "PASS")
        s = result["summary"]
        self.assertEqual((s["anchors"], s["quote_match_states"], s["quotes_on_stated_page"]), (1, {"MATCH": 1}, 1))
        self.assertEqual(s["quotes_published_verbatim"], 0)
        redacted = (self.out / "output-redacted.md").read_text(encoding="utf-8")
        self.assertNotIn(QUOTE, redacted)
        self.assertIn(sha256(QUOTE.encode("utf-8")), redacted)
        self.assertEqual(load_json((self.out / "check.json").read_bytes())["status"], "PASS")
        self.assertIn("says nothing about whether any claim is correct", result["meaning"])

    def test_run_1_style_output_refused_and_nothing_public_written(self):
        self.complete_run(RUN1_STYLE)
        result = self.check()
        self.assertEqual(result["status"], "REFUSED")
        self.assertIn("SOURCE_ANCHORS_MISSING", result["reason"])
        self.assertEqual(sorted(p.name for p in self.out.iterdir()), ["check.json", "output.md", "receipt.json"])

    def test_source_text_left_in_a_block_quote_is_refused(self):
        source = "Mu lambda sigma tau upsilon phi chi psi omega alpha beta gamma delta epsilon zeta eta theta"
        text = GOOD.replace("## READ RECORD", f"> {source}\n\n## READ RECORD")
        self.complete_run(text)
        with mock.patch.object(local, "run_pdftotext", return_value=EXTRACTION + source + "\n\f"):
            result = check_run(self.out, self.pdf, tool=lambda: TOOL)
        self.assertEqual(result["status"], "REFUSED")
        self.assertIn("SOURCE_OVERLAP", result["reason"])
        self.assertFalse((self.out / "output-redacted.md").exists())

    def test_wrong_pdf_refused(self):
        self.complete_run(GOOD)
        other = self.pdf.with_name("other.pdf")
        other.write_bytes(b"%PDF-1.4\n% different\n")
        with self.assertRaisesRegex(ContractError, "SOURCE_PDF_HASH_MISMATCH"):
            check_run(self.out, other, tool=lambda: TOOL)

    def test_edited_output_refused(self):
        self.complete_run(GOOD)
        (self.out / "output.md").write_text(GOOD + "edit", encoding="utf-8")
        with self.assertRaisesRegex(ContractError, "OUTPUT_HASH_MISMATCH"):
            self.check()

    def test_incomplete_run_not_checked(self):
        self.run_plan(Transport((200, stream(text=GOOD, stop="max_tokens"))))
        with self.assertRaisesRegex(ContractError, "RUN_NOT_COMPLETE: TRUNCATED"):
            self.check()

    def test_check_runs_once(self):
        self.complete_run(GOOD)
        self.check()
        with self.assertRaisesRegex(ContractError, "CHECK_ALREADY_PRESENT"):
            self.check()

    def test_repository_untouched(self):
        before = sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*"))
        self.complete_run(GOOD)
        self.check()
        self.assertEqual(sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*")), before)

    def test_cli_check_output_exit_codes(self):
        self.complete_run(RUN1_STYLE)
        with mock.patch.object(local, "run_pdftotext", return_value=EXTRACTION), \
                mock.patch("atlas.runner.check.tool_version", return_value=TOOL):
            self.assertEqual(main(["check-output", str(self.out), "--pdf", str(self.pdf)]), 1)

    @unittest.skipUnless(shutil.which("pdftotext"), "pdftotext not installed")
    def test_real_pdftotext_on_a_generated_pdf(self):
        pdf = tiny_pdf(QUOTE)
        self.pdf.write_bytes(pdf)
        self.plan["inputs"]["source_pdf"].update(sha256=sha256(pdf), bytes=len(pdf))
        self.complete_run(GOOD)
        result = check_run(self.out, self.pdf)
        self.assertEqual(result["status"], "PASS", result.get("reason"))
        self.assertEqual(result["summary"]["quote_match_states"], {"MATCH": 1})
        self.assertTrue(result["extraction"]["tool"].startswith("pdftotext version"))


class MakePlan(CheckFixture):
    def test_plan_from_files_validates_and_pins_hashes(self):
        plan = planmod.make_plan(self.root, self.pdf, plan_id="urn:atlas:runplan:x:1",
                                 run_prompt="prompts/run-prompt.txt", instrument="prompts/instrument.txt",
                                 declared_at="2026-12-12T00:00:00Z", declared_by="test")
        self.assertEqual(plan["inputs"]["source_pdf"]["sha256"], sha256(self.pdf.read_bytes()))
        self.assertEqual(plan["inputs"]["run_prompt"]["sha256"], sha256(b"RUN PROMPT\n"))
        self.assertEqual(plan["tools"], [])

    def test_inputs_must_be_in_the_repository(self):
        for bad in ("prompts/missing.txt", "../private/source.pdf"):
            with self.subTest(bad=bad), self.assertRaisesRegex(ContractError, "INPUT_NOT_IN_REPOSITORY"):
                planmod.make_plan(self.root, self.pdf, plan_id="p", run_prompt=bad, instrument="prompts/instrument.txt",
                                  declared_at="t", declared_by="t")

    def test_non_pdf_refused(self):
        self.pdf.write_bytes(b"not a pdf")
        with self.assertRaisesRegex(ContractError, "SOURCE_NOT_PDF"):
            planmod.make_plan(self.root, self.pdf, plan_id="p", run_prompt="prompts/run-prompt.txt",
                              instrument="prompts/instrument.txt", declared_at="t", declared_by="t")

    def test_cli_plan_then_check(self):
        out = self.pdf.with_name("plan.json")
        args = ["plan", "--id", "urn:atlas:runplan:x:1", "--pdf", str(self.pdf), "--run-prompt",
                "prompts/run-prompt.txt", "--instrument", "prompts/instrument.txt", "--out", str(out),
                "--root", str(self.root)]
        self.assertEqual(main(args), 0)
        self.assertEqual(main(args), 2)  # never overwrites
        self.assertEqual(main(["check", str(out), "--root", str(self.root)]), 0)
        self.assertEqual(json.loads(out.read_text())["content_order"][-1], "run_prompt")


if __name__ == "__main__":
    unittest.main()
