"""python -m atlas.runner plan|check|run|check-output|verify — plan-locked model runs.

plan          write a claim-extraction plan for one PDF (hashes taken from the files). No network.
check         validate a plan and its repository inputs; print the plan's sha256. No network.
run           send the plan once, then run the private anchor check on the result (skip with
              --no-check). Needs ANTHROPIC_API_KEY in the environment, the source PDF and, for
              the check, pdftotext. Writes to --out, outside the repo: output.md, thinking.txt (if
              any), receipt.json; then check.json and, if it passes, anchor-verification.json and
              output-redacted.md.
check-output  run the private anchor check on an existing run directory.
verify        recheck the private files in a run directory against its receipt.

Exit codes: 0 COMPLETE (and check PASS when checked); 1 run recorded but not COMPLETE, or the
check refused the output; 2 refused before sending (plan, inputs, key or output directory).
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys

from ..contract import ContractError, load_json, read_artifact, sha256
from . import plan as planmod
from .check import check_run
from .run import execute, verify


def report_check(result: dict) -> dict:
    keep = {"status": result["status"]}
    if result["status"] == "PASS":
        s = result["summary"]
        keep.update(anchors=s["anchors"], quote_match_states=s["quote_match_states"],
                    quotes_on_stated_page=s["quotes_on_stated_page"])
    else:
        keep["reason"] = result["reason"]
    return keep


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    m = sub.add_parser("plan")
    m.add_argument("--id", required=True, help="plan id, e.g. urn:atlas:runplan:shen-claim-map-api:1")
    m.add_argument("--pdf", type=Path, required=True)
    m.add_argument("--run-prompt", required=True, help="repository path of the run prompt")
    m.add_argument("--instrument", default=planmod.DEFAULT_INSTRUMENT)
    m.add_argument("--purpose", default="")
    m.add_argument("--declared-by", default="repository owner")
    m.add_argument("--out", type=Path, required=True)
    m.add_argument("--root", type=Path, default=Path("."))
    c = sub.add_parser("check")
    c.add_argument("plan", type=Path)
    c.add_argument("--root", type=Path, default=Path("."))
    r = sub.add_parser("run")
    r.add_argument("plan", type=Path)
    r.add_argument("--pdf", type=Path, required=True)
    r.add_argument("--out", type=Path, required=True)
    r.add_argument("--root", type=Path, default=Path("."))
    r.add_argument("--no-check", action="store_true", help="skip the private anchor check after the run")
    r.add_argument("--allow-in-repo", action="store_true", help="permit --out inside the repository (not for real sources)")
    k = sub.add_parser("check-output")
    k.add_argument("run_dir", type=Path)
    k.add_argument("--pdf", type=Path, required=True)
    v = sub.add_parser("verify")
    v.add_argument("run_dir", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "plan":
            if args.out.exists():
                raise ContractError(f"PLAN_EXISTS: {args.out}")
            now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            plan = planmod.make_plan(args.root, args.pdf, plan_id=args.id, run_prompt=args.run_prompt,
                                     instrument=args.instrument, purpose=args.purpose, declared_at=now,
                                     declared_by=args.declared_by)
            data = (json.dumps(plan, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
            args.out.write_bytes(data)
            print(json.dumps({"plan": plan["id"], "plan_sha256": sha256(data), "written": str(args.out)},
                             sort_keys=True))
            return 0
        if args.command == "check":
            plan, data = planmod.load(args.plan)
            for key in ("instrument", "run_prompt"):
                read_artifact(args.root, plan["inputs"][key])
            print(json.dumps({"plan": plan["id"], "plan_sha256": sha256(data), "inputs": "REPOSITORY_INPUTS_MATCH",
                              "source_pdf": "CHECKED_AT_RUN_TIME"}, sort_keys=True))
            return 0
        if args.command == "run":
            plan, data = planmod.load(args.plan)
            receipt = execute(plan, data, args.root, args.pdf, args.out, os.environ.get("ANTHROPIC_API_KEY", ""),
                              allow_in_repo=args.allow_in_repo)
            summary = {"status": receipt["status"], "model_reported": receipt["response"]["model_reported"],
                       "stop_reason": receipt["response"]["stop_reason"],
                       "output_sha256": receipt["response"]["output"]["sha256"],
                       "receipt": str(args.out / "receipt.json")}
            ok = receipt["status"] == "COMPLETE"
            if ok and not args.no_check:
                try:
                    checked = check_run(args.out, args.pdf)
                except ContractError as exc:
                    checked = {"status": "NOT_RUN", "reason": str(exc)}
                summary["check"] = report_check(checked)
                ok = checked["status"] == "PASS"
            print(json.dumps(summary, sort_keys=True))
            return 0 if ok else 1
        if args.command == "check-output":
            result = check_run(args.run_dir, args.pdf)
            print(json.dumps(report_check(result), sort_keys=True))
            return 0 if result["status"] == "PASS" else 1
        receipt = load_json((args.run_dir / "receipt.json").read_bytes())
        result = verify(receipt, args.run_dir)
        print(json.dumps(result, sort_keys=True))
        return 0 if all(v == "MATCH" for v in result.values()) else 1
    except (ContractError, OSError) as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
