"""Build or byte-check the committed reader without writing during check."""
import argparse
from pathlib import Path

from ..contract import ContractError
from .browse import browse
from .pages import audit_page, power_page
from .receipts import verified
from .shen import load_shen, shen_page

ROOT = Path(__file__).resolve().parents[2]
OUT = Path("docs/atlas/reader")


def render(root):
    power, audit = verified(root)
    ev, q, x = power
    other, a = audit
    abbreviation = a["audit"]["run_id"].split(":")[3].split("-")[0]
    shen = load_shen(root)
    run = shen[1]
    items = [
        ("power-posing", q["question"]["short_title"],
         q["question"]["as_of"] + " · " + x["paper"]["citation"] + " · " + x["paper"]["work_id"], ev),
        ("ajr2001", abbreviation[:-4].upper() + " " + abbreviation[-4:] + " · " + a["paper"]["title"], a["paper"]["work_id"] + " · " + a["audit"]["run_id"], other),
        ("shen", run["source"]["packet_source_id"].title() + " · Claim map",
         run["source"]["work_id"] + " · " + run["id"], shen[0]),
    ]
    return {
        "index.html": browse(items),
        "shen/index.html": shen_page(*shen),
        "power-posing/index.html": power_page(*power),
        "ajr2001/index.html": audit_page(*audit),
    }


def run(command, root=ROOT):
    pages = render(root)
    dest = root / OUT
    if command == "check":
        actual = {f.relative_to(dest).as_posix() for f in dest.rglob("*.html")}
        stale = actual ^ pages.keys()
        stale.update(k for k in actual & pages.keys() if (dest / k).read_bytes() != pages[k])
        if stale:
            raise ContractError("STALE_READER: " + ", ".join(sorted(stale)))
    elif command == "build":
        for name, body in pages.items():
            (dest / name).parent.mkdir(parents=True, exist_ok=True)
            (dest / name).write_bytes(body)
    else:
        raise ValueError(command)
    return sorted(pages)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "check"])
    try:
        print("PASS", *run(parser.parse_args().command))
    except (ContractError, OSError) as exc:
        parser.exit(1, str(exc) + "\n")
