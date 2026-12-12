"""python -m atlas.runner check|run|verify — plan-locked model runs (stage 1).

check   validate a plan and its repository inputs; print the plan's sha256. No network.
run     send the plan once. Needs ANTHROPIC_API_KEY in the environment and the source PDF.
        Writes output.md, thinking.txt (if any) and receipt.json to --out, outside the repo.
verify  recheck the private files in a run directory against its receipt.

Exit codes: 0 COMPLETE; 1 run recorded but not COMPLETE (truncated, refused, incomplete,
HTTP or network error); 2 refused before sending (plan, inputs, key or output directory).
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

from ..contract import ContractError, load_json, read_artifact, sha256
from . import plan as planmod
from .run import execute, verify


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("check")
    c.add_argument("plan", type=Path)
    c.add_argument("--root", type=Path, default=Path("."))
    r = sub.add_parser("run")
    r.add_argument("plan", type=Path)
    r.add_argument("--pdf", type=Path, required=True)
    r.add_argument("--out", type=Path, required=True)
    r.add_argument("--root", type=Path, default=Path("."))
    r.add_argument("--allow-in-repo", action="store_true", help="permit --out inside the repository (not for real sources)")
    v = sub.add_parser("verify")
    v.add_argument("run_dir", type=Path)
    args = parser.parse_args(argv)
    try:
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
            print(json.dumps({"status": receipt["status"], "model_reported": receipt["response"]["model_reported"],
                              "stop_reason": receipt["response"]["stop_reason"],
                              "output_sha256": receipt["response"]["output"]["sha256"],
                              "receipt": str(args.out / "receipt.json")}, sort_keys=True))
            return 0 if receipt["status"] == "COMPLETE" else 1
        receipt = load_json((args.run_dir / "receipt.json").read_bytes())
        result = verify(receipt, args.run_dir)
        print(json.dumps(result, sort_keys=True))
        return 0 if all(v == "MATCH" for v in result.values()) else 1
    except (ContractError, OSError) as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
