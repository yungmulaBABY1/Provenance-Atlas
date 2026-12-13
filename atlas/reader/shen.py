"""Exploratory claim map only. No source quotations or downstream analysis."""
from collections import Counter
import re

from ..contract import ContractError, read_artifact
from ..extraction.output import parse
from ..view.model import first, verify
from .receipts import Evidence
from .render import badge, detail, document, group, link, p, panel

DIRECTORY = "tests/atlas/extraction/shen-run1/receipt"


def load_shen(root):
    # This extraction has no EvidenceCheck or question dependency. Use the
    # same verifier as the paper view without calling its S2-only builder.
    verified = verify(root / DIRECTORY, root)
    ev = Evidence(root)
    manifest = ev.include(verified["receipt"])
    ev.bind("shen")
    pin = manifest["input_context"]["public"]["redacted_output"]
    parsed = parse(read_artifact(root, pin).decode("utf-8"))
    anchors = ev.of("SourceAnchor")
    exported = {a["id"]: a for a in parsed["anchors"]}
    if len(exported) != len(parsed["anchors"]) or set(exported) != {a["anchor_id"] for a in anchors}:
        raise ContractError("READER_ANCHOR_SET")
    for row in anchors:
        entry = exported[row["anchor_id"]]
        if row["published_verbatim"] or entry["quote"] is not None or row["kind"] != entry["kind"]:
            raise ContractError("READER_QUOTE_EXPOSURE")
        if row["kind"] == "QUOTE":
            proof = entry["withheld"]
            if not proof or proof["quote_sha256"] != row["verification"]["quote_sha256"]:
                raise ContractError("READER_WITHHOLDING_PIN")
    run = first(verified["records"], "ExtractionRun")
    return ev, run, pin, exported


def shen_page(ev, run, pin, exported):
    claim_map = first(ev.of("ExtractedClaimMap"), "ExtractedClaimMap")
    anchors = sorted(ev.of("SourceAnchor"), key=lambda row: exported[row["anchor_id"]]["line"])
    counts = Counter(a["verification"]["state"] for a in anchors if a["kind"] == "QUOTE")
    intro = (p(run["source"]["work_id"] + " · " + run["id"], "mono")
             + p(run["method"]["scope"]) + badge(run["preflight"]["run_disposition"])
             + p(run["runner"]["identity"] + " · " + run["runner"]["basis"]
                 + " · runner verification " + run["runner"]["verification"])
             + p("Exploratory model statements. Field labels describe the producer’s assessment. "
                 "Quote checks test text matching only. All quote text is withheld.", "warn")
             + p(f"{len(anchors)} anchors · {sum(counts.values())} withheld quotes")
             + " ".join(badge(f"{state} · {counts[state]}") for state in sorted(counts))
             + detail("Run conditions and redaction pin", {
                 "instrument": run["method"]["instrument"], "preflight": run["preflight"]["note"],
                 "web_search": run["conditions"]["web_search"], "redacted": pin}))
    panels, fields, index = [], [], []
    for number, field in claim_map["fields"].items():
        title = number + " · " + field["native_label"]
        key = "field-" + number
        # Redacted anchor blocks are not the only quotation risk. The model
        # also embeds quoted fragments in its table cells. Omit those too.
        content = re.sub(r'"[^"]*"', "[quotation omitted]", field["table_content"])
        if '"' in content:
            raise ContractError("READER_UNPAIRED_QUOTE")
        fields.append((key, title, field["status"]))
        body = (p(content, "note") + p("Producer verification label") + badge(field["verification_state"])
                + p("Instrument label · " + field["instrument_label"]) + badge(field["label_status"]))
        for a in anchors:
            if a["field"] == number:
                body += link(a["anchor_id"], a["anchor_id"] + " · " + a["verification"]["state"])
        panels.append(panel(key, title, body, field["status"], [claim_map["id"], run["id"]]))
    for a in anchors:
        key, state = a["anchor_id"], a["verification"]["state"]
        title = key + " · " + a["kind"] + " · " + a["field"]
        index.append((key, title, state))
        body = p(f'output-redacted.md · line {exported[key]["line"]}', "mono")
        if a["kind"] == "QUOTE":
            body += p("Quote withheld", "warn")
        if a["stated_page"] is not None:
            body += p(f'Page {a["stated_page"]} · {a["stated_section"] or "—"}')
        if a["field"] in claim_map["fields"]:
            body += link("field-" + a["field"], "Return to field " + a["field"])
        for ref in a["refers_to"]:
            body += link(ref, a["kind"] + " · documented reference · " + ref)
        # Exclude diagnostics and free text. They can describe differences in wording.
        body += detail("Recorded anchor check", {k: v for k, v in a["verification"].items()
                                                  if k in {"state", "location", "found_page", "page_consistent",
                                                           "quote_sha256", "normalized_quote_sha256"}})
        panels.append(panel(key, title, body, state, [a["id"]]))
    overview = group("Claim map · model output", fields) + group("Anchors", index)
    title = run["source"]["packet_source_id"].title() + " · Claim map"
    return document(title, ev, overview, panels, fields[0][0], intro)
