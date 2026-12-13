"""Display paths through existing records. No synthetic Relationship rows."""
from ..contract import ContractError
from .render import badge, esc, link, p, panel


def edge(left, right, key, meaning, state):
    label = f'{meaning} · {state}'
    return (f'<div class="edge" data-state="{esc(state)}">'
            + link(left, left) + link(key, label) + link(right, right) + "</div>")


def network(ev, panels):
    members = {m["work_id"]: m for m in ev.of("QuestionMember")}
    graph = ['<section class="network"><h2>Evidence network</h2>',
             p("Select a node or arrow. Documented means the record establishes the link. "
               "Support and claim identity require separate assessment. List filters leave this graph intact.")]
    for f in ev.of("AuditFinding"):
        fid = "F" + str(f["native"]["number"])
        graph.append('<div class="path">' + link(fid, fid + " · " + f["import_status"] + " · " + f["assessment"]))
        # The finding belongs to an audit. Its subject paper is not necessarily
        # the paper supplying a cited passage, nor a verified match to field 6.
        run = ev.rows[f["audit_run_id"]]
        member = members.get(run.get("target_work_id"))
        if member and run["type"] == "AuditRun":
            dest = member["label"]
            k = fid + "-target"
            graph.append(edge(fid, dest, k, "audit target", "documented"))
            align = [a for a in ev.of("TargetAlignment") if a["finding_id"] == f["id"]]
            body = (p("AuditFinding.audit_run_id → AuditRun.target_work_id → QuestionMember.work_id")
                    + p("This identifies the archived audit’s paper. It does not establish claim identity.")
                    + "".join(badge(a["claim_identity"]) for a in align)
                    + link(fid, fid + " · " + f["import_status"]) + link(dest, dest + " · " + member["record_state"]))
            panels.append(panel(k, f"{fid} → {dest} · audit target", body, "documented",
                                [f["id"], run["id"], member["id"], member["work_id"], *[a["id"] for a in align]]))
        else:
            graph.append(p("Audit target · unresolved", "warn"))
        for rel in ev.of("Relationship"):
            if rel["subject_id"] != f["id"]:
                continue
            pid = ev.rows[rel["object_id"]]["native_id"]
            state = mapping_state(rel)
            graph.append(edge(fid, pid, fid + "-" + pid, "cites as evidence", state))
        graph.append("</div>")

    graph.append("<h3>Passage sources</h3>")
    for passage in ev.of("Passage"):
        pid = passage["native_id"]
        version = ev.rows[passage["source_version_id"]]
        member = members.get(version.get("work_id"))
        if member and version["type"] == "SourceVersion":
            graph.append(edge(pid, member["label"], pid, "from paper", "documented"))
        else:
            graph.append(p(pid + " · paper unresolved"))
    for member in members.values():
        for desc in member["described_in"]:
            passage = ev.rows[desc["passage_id"]]
            if passage["native_id"] != desc["native_id"]:
                raise ContractError("READER_DESCRIPTION_ID")
            pid, dest = passage["native_id"], member["label"]
            k = pid + "-about-" + dest
            graph.append("<h3>Secondary description only</h3>")
            graph.append(edge(pid, dest, k, "describes", "documented"))
            body = (p(desc["about_basis"]) + p(desc["label"]) + link(pid, pid)
                    + link(dest, dest + " · " + member["record_state"]))
            panels.append(panel(k, f"{pid} → {dest}", body, "documented",
                                [member["id"], passage["id"]]))
    graph.append("<h3>Metadata only · primary text unavailable</h3>")
    for m in members.values():
        if m["record_state"] == "METADATA_ONLY":
            graph.append(link(m["label"], m["label"] + " · " + m["title"]) + p(m["work_id"], "mono"))
    return "".join(graph) + "</section>"


def mapping_state(rel):
    if rel["relation_basis"] == "DOCUMENTED_IMPORT_MAPPING":
        return "documented"
    return "unresolved"
