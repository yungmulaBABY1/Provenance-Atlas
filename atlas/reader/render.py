"""Offline HTML. All content and deep links work without JavaScript."""
from html import escape
import json
from pathlib import Path

from ..contract import ContractError, sha256
from .receipts import REVISION

HERE = Path(__file__).parent


def esc(value):
    return escape(str(value))


def p(text, style=""):
    return f'<p class="{style}">{esc(text)}</p>'


def badge(text):
    return f'<span class="badge">{esc(text)}</span>'


def link(key, title):
    return f'<a href="#{esc(key)}">{esc(title)}</a>'


def detail(title, value):
    content = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True)
    return f'<details><summary>{esc(title)}</summary><pre>{esc(content)}</pre></details>'


def native(labels):
    return " ".join(badge(label["native"]) for label in labels)


# Only state fields. Never serialize arbitrary record bodies or free-text
# evidence, even inside hidden UI, downloads or script data.
STATES = set("""
verification_state verification state result match normalized_match exact_match
declared_hash_match version_confidence status field_status producer_verification_state
claim_identity claim_link_identity assessment import_status source_eligibility
epistemic_status relation_basis decision_status imported_disposition independence
finding_level_effect human_adjudication target_binding checker_status human_review
adapter_source_eligibility semantic_review syntax producing_instrument_compliance
lock_verification access_outcome per_check_eligibility record_state human_decisions
challenge_state outcome decision_by binding mismatched disposition run_disposition
finding_assessment finding_import_status designated_target_state eligibility
label_status location page_consistent published_verbatim public_release
""".split())


def states(record):
    """Keep the path to each native state so e.g. model and checker stay distinct."""
    result = {}

    def visit(obj, path):
        if isinstance(obj, dict):
            for k, v in obj.items():
                name = f"{path}.{k}" if path else k
                if k in STATES and not isinstance(v, (list, dict)):
                    result[name] = v
                elif k in {"adapter_source_eligibility", "per_check_eligibility"}:
                    result[name] = v
                elif isinstance(v, (dict, list)):
                    visit(v, name)
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                visit(v, f"{path}[{i}]")

    visit(record, "")
    if record["type"] == "AuditFinding":
        result["native.labels"] = record["native"]["labels"]
    return result


def record_key(rid):
    return "r-" + sha256(rid.encode())[:20]


def refs(ids):
    return "".join(link(record_key(i), i) for i in dict.fromkeys(ids))


def panel(key, title, body, status="", ids=()):
    source = f'<h3>Source records</h3><div class="refs">{refs(ids)}</div>' if ids else ""
    return (f'<article class="sheet" id="{esc(key)}" tabindex="-1">'
            f'{badge(status) if status else ""}<h2>{esc(title)}</h2>{body}{source}'
            '<a class="return" href="#top">↑ Overview</a></article>\n')


def group(title, entries):
    return (f'<section class="group"><h2>{esc(title)} <small>{len(entries)}</small></h2>'
            + "".join(f'<div class="entry">{link(k, label)}{badge(s)}</div>'
                      for k, label, s in entries) + '</section>')


def provenance(ev):
    rows = []
    panels = []
    for rid, row in ev.rows.items():
        directory, line, checksum = ev.locations[rid]
        key = record_key(rid)
        rows.append((key, rid, row["type"]))
        body = (p(rid, "mono") + p(f"{directory}/records.jsonl · line {line}", "mono")
                + p("Row SHA-256 excluding line ending") + p(checksum, "mono"))
        flags = states(row)
        if flags:
            body += '<h3>Recorded states</h3><pre>' + esc(json.dumps(
                flags, indent=2, sort_keys=True, ensure_ascii=False)) + '</pre>'
        else:
            body += p("No separate verification label displayed for this record.")
        body += '<h3>Native references</h3><div class="refs">' + refs(row["refs"]) + '</div>'
        panels.append(panel(key, row["type"], body, row["schema_version"]))
    index = '<details id="records"><summary>Record index · ' + str(len(rows)) + '</summary>'
    return index + group("Records", rows) + '</details>', "".join(panels)


def document(title, ev, overview, panels, focus, intro):
    records, sources = provenance(ev)
    template = (HERE / "reader.html").read_text(encoding="utf-8")
    values = {
        "title": esc(title), "intro": intro, "focus": esc(focus),
        "css": (HERE / "style.css").read_text(encoding="utf-8"),
        "js": (HERE / "reader.js").read_text(encoding="utf-8"),
        "overview": overview + records, "panels": "".join(panels) + sources,
        "revision": REVISION, "hashes": detail("Receipt SHA-256 · manifests and records", ev.files),
    }
    html = template.format_map(values)
    if "/stoken/" in html.lower():
        raise ContractError("READER_RESTRICTED_LOCATOR")
    return html.encode()
