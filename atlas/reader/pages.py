"""Small source-light selections from the replayed question, extraction and audit."""
from ..contract import ContractError
from ..view.model import first
from .network import mapping_state, network
from .render import badge, detail, document, esc, group, link, native, p, panel


def role(source):
    roles = [a["labels"][0]["native"] for a in source["audit"]]
    roles.extend("Secondary description in " + d["native_id"] for d in source["described_in"])
    return ", ".join(dict.fromkeys(roles))


def power_page(ev, q, x):
    question = q["question"]
    run = first(ev.of("AuditRun"), "AuditRun")
    works = {s["work_id"]: s["label"] for s in q["sources"]}
    target = works[run["target_work_id"]]
    focus = works[x["paper"]["work_id"]]
    panels = []
    title = question["short_title"]
    check = x["check"]
    anchor = check["evidence_anchor"]
    papers = []
    passages = {}
    for s in q["sources"]:
        key = s["label"]
        work = ev.rows[s["work_id"]]
        name = work["metadata"]["title"]
        state = s["state"]["native"]
        papers.append((key, key + " · " + name, state))
        body = p(work["id"], "mono") + p(role(s)) + native(s["access"])
        if state != "METADATA_ONLY":
            body += p(s["citation"]) + p(" ".join(s["version_notes"]))
            if key == focus:
                body += (link("claim", "Extracted claim") + link(anchor, "Source · " + anchor)
                         + link("check", check["name"]) + p(x["paper_says_note"]))
            for c in s["checks"]:
                body += p(c["check_id"] + " · " + c["scope"]) + badge(c["eligibility"]["native"])
            for passage in s["passages"]:
                pid = passage["native_id"]
                row = first(ev.of("Passage"), "Passage", native_id=pid)
                if ev.rows[row["source_version_id"]]["work_id"] != work["id"]:
                    raise ContractError("READER_PASSAGE_SOURCE")
                passages[row["id"]] = pid
                body += link(pid, pid + " · " + passage["label"])
                text = (p(passage["label"]) + p("Passage text withheld.") + link(key, "Source · " + key)
                        + p(row["version_confidence"])
                        + p("documented · Passage.source_version_id → SourceVersion.work_id"))
                for rel in ev.of("PassageLink"):
                    if rel["passage_id"] == row["id"]:
                        aid = ev.rows[rel["source_anchor_id"]]["anchor_id"]
                        text += link(aid, aid + " · documented location") + p(rel["relation_basis"])
                panels.append(panel(pid, f'{key} · page {passage["page"]}', text, row["match"],
                                    [row["id"], row["receipt_id"], row["source_version_id"]]))
        panels.append(panel(key, key + " · " + name, body, state, [work["id"], *s["refs"]]))

    coverage = "".join(p(f'{c["phrase"]} · {c["count"]}/{c["denominator"]}') for c in q["coverage"])
    scope = (p(question["text"]) + badge(question["confirmation"]["native"])
             + p(q["corpus"]["selection_rule"]) + coverage
             + "".join(p(i["item"]) for i in q["not_established"]))
    panels.append(panel("scope", title, scope, question["wording"]["native"], question["refs"]))
    summary = p(question["text"]) + p(f'{q["corpus"]["kind"]["native"]} · {question["as_of"]} · '
                                       f'{len(papers)} papers · {len(ev.rows)} records')
    summary += link("scope", "Scope, coverage and limitations")
    summary += p(f'Imported audit target · {target}. Finding labels belong to the archived run. '
                 'No current adjudicated conclusion is established.', "warn")

    extraction = first(ev.of("ExtractionRun"), "ExtractionRun")
    producer = p(extraction["runner"]["identity"]) + badge(extraction["runner"]["verification"])
    producer += p(extraction["preflight"]["run_disposition"])
    panels.append(panel("claim", focus + " · Model extraction", producer + p(x["claim"]["text"], "note")
                        + link(focus, "Paper · " + focus) + link(anchor, "Read source · " + anchor)
                        + link("check", check["name"]), ids=x["claim"]["refs"]))
    numbers = check["sub_checks"][0]["detail"]["rows"]
    contrast = " · ".join(f'{n["statistic"]} {n["paper"]}' for n in numbers)
    body = (p(contrast, "note") + p(check["scope"]) + p("Outside scope · " + " · ".join(check["not_checked"]))
            + link(anchor, "Read source · " + anchor) + link("claim", "Compare extracted claim")
            + detail("Recorded subchecks", check["sub_checks"]))
    panels.append(panel("check", check["name"], body, check["result"]["native"], check["refs"]))
    overview = network(ev, panels) + group("Papers", papers)
    overview += group("Claim and source", [
        ("claim", focus + " · " + x["claim"]["text"], extraction["runner"]["verification"]),
        (anchor, "Source · " + anchor, first(ev.of("SourceAnchor"), "SourceAnchor", anchor_id=anchor)["verification"]["state"]),
        ("check", check["name"], check["result"]["native"])])
    findings = []
    edges = []
    for f in ev.of("AuditFinding"):
        fid = "F" + str(f["native"]["number"])
        status = f["import_status"] + " · " + f["assessment"]
        findings.append((fid, f"{fid} · {target}", status))
        body = (p("Archived model output · " + target, "warn") + p(f["native"]["fields"]["Finding"])
                + badge(f["source_eligibility"]) + detail("Native labels", f["native"]["labels"])
                + link(fid + "-target", "Audit target · " + target + " · documented"))
        for rel in ev.of("Relationship"):
            if rel["subject_id"] != f["id"]:
                continue
            if rel["kind"] != "cites_as_evidence":
                raise ContractError("READER_RELATION")
            pid = passages[rel["object_id"]]
            k = fid + "-" + pid
            label = mapping_state(rel)
            edges.append((k, f'{fid} → {pid} · {rel["kind"]}', label))
            body += link(k, f'{label} · {rel["kind"]} → {pid}')
            text = (p(rel["relation_basis"]) + badge(rel["epistemic_status"])
                    + p("The mapping records a reference. Support is unresolved.")
                    + link(fid, fid + " · " + status) + link(pid, pid))
            panels.append(panel(k, f'{fid} → {pid} · {rel["kind"]}', text, label,
                                [rel["id"], *rel["refs"]]))
        panels.append(panel(fid, "Finding · " + fid, body, status, [f["id"], f["audit_run_id"]]))
    overview += group("Imported findings", findings) + group("Evidence references", edges)
    reviews = []
    for i, review in enumerate(x["reviews"]):
        k = "review-" + str(i)
        raw = ev.rows[review["refs"][0]]
        reviews.append((k, review["review_id"], raw["imported_disposition"]))
        body = (badge(raw["imported_disposition"]) + p(review["reviewer"]) + p(review["context"]) + p(review["proposition"], "note")
                + p(raw["exposure"]) + p("Independence · " + raw["independence"])
                + p("Finding-level effect · " + raw["finding_level_effect"])
                + p("Human adjudication · " + raw["human_adjudication"])
                + detail("Qualifications", review["parts"]))
        panels.append(panel(k, review["review_id"], body, raw["decision_status"], review["refs"]))
    overview += group("Model reviews of a summary", reviews)

    quotes = {r["anchor_id"]: r["text"] for r in x["paper_says"]}
    anchors = []
    for a in x["technical"]["anchors"]:
        k = a["anchor_id"]
        name = f'{k} · {a["kind"]} · {a["section"] or "—"}'
        anchors.append((k, name, a["state"]))
        text = f'<blockquote>{esc(quotes[k])}</blockquote>' if k in quotes else p(
            "Quote withheld." if a["kind"] == "QUOTE" else a["kind"])
        text += p(a["state_plain"] or a["state"]) + link(focus, "Source · " + focus)
        if k == anchor:
            text += link("claim", "Model extraction") + link("check", check["name"])
        panels.append(panel(k, name, text + detail("Location and verification", a),
                            a["state"], [a["record_id"]]))
    overview += group("Anchors", anchors)
    return document(title, ev, overview, panels, focus, summary)


def audit_page(ev, a):
    paper, audit = a["paper"], a["audit"]
    panels, sources, findings, reviews = [], [], [], []
    intro = (p(paper["work_id"], "mono") + p(audit["boundary"]) + badge(audit["checker"]["native"])
             + p(audit["producer"] + " · " + audit["producer_verification"]["native"])
             + badge(audit["human_review"]["native"]) + detail("Limits", audit["limitations"]))
    for i, source in enumerate(a["sources"]):
        k = "paper-" + str(i)
        status = source["read"]["native"]
        sources.append((k, source["title"], status))
        body = p(source["work_id"], "mono") + p(a["passage_text_note"])
        if source["target"]:
            focus = k
            body += link("claim", "Model-restated claim") + p(paper["note"])
        panels.append(panel(k, source["title"], body, status, source["refs"]))
    claim = a["claim"]
    panels.append(panel("claim", "Model-restated claim", p(claim["text"], "note") + p(claim["producer"])
                        + detail("Provenance", claim["provenance"]) + link(focus, paper["title"]),
                        claim["producer_verification"], claim["refs"]))
    for f in a["findings"]:
        k = "finding-" + str(f["number"])
        state = " · ".join(s["native"] for s in f["record"])
        findings.append((k, f["title"], state))
        body = p("Native run labels · historical model assessment") + native(f["labels"]) + p("Target alignment") + native(f["alignment"])
        panels.append(panel(k, f["title"], body, state, f["refs"]))
    for r in a["items"]:
        k = "item-" + str(r["number"])
        reviews.append((k, r["code"], "disputed" if r["differ"] else r["state"]["native"]))
        body = p(r["instruction"])
        ids = list(r["refs"])
        for ch in r["challenges"]:
            body += (p(ch["challenger"]) + badge(ch["outcome"]["native"])
                     + detail("Exposure and transcription", [ch["seen_before"], ch["transcription"]]))
            ids.extend(ch["refs"])
        panels.append(panel(k, r["code"], body, r["state"]["native"], ids))
    overview = (group("Papers", sources) + group("Claim", [("claim", claim["text"], "Producer label · " + claim["producer_state"])])
                + group("Imported findings", findings) + group("Review items", reviews))
    return document(paper["title"], ev, overview, panels, focus, intro)
