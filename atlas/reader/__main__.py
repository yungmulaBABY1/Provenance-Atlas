"""Build or byte-check the committed reader without writing during check."""
import argparse
from pathlib import Path

from ..contract import ContractError
from .pages import audit_page, power_page
from .receipts import verified

ROOT = Path(__file__).resolve().parents[2]
OUT = Path("docs/atlas/reader")


def render(root):
    power, audit = verified(root)
    return {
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
