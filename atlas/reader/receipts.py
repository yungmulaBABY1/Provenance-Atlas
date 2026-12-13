"""Index the exact bytes authorized by atlas.view's content replays."""
from pathlib import Path

from ..contract import ContractError, digest, load_json, sha256
from ..view.audit import load_bundle
from ..view.pages import render_all

# Immutable source revision, independent of HEAD (including shallow CI clones).
# Bind it to the complete path/hash set. Never claim an old revision on new bytes.
REVISION = "8ad5c125e2e83e1e93288d5960fc81b70726b228"
PINS = {
    "shen": "d8fb0d5902436affe6449713f4b10daf304cd11816f2edf99caefaaf1b648023",
    "power-posing": "9087270662e3b9d27d9353d9c6f229b5651d88015c470764f7f589e75101ce34",
    "ajr2001": "5f533e8c3d742bd8cb9c04d45c9bdc4d300b5e2ea3f6a2944be08ad8ab264f78",
}


class Evidence:
    def __init__(self, root):
        self.root = root
        self.files = {}
        self.rows = {}
        self.locations = {}

    def include(self, pin):
        """Use the native loader only after replay. Check both files again
        against the verifier's pins before using any of their rows."""
        if "path" in pin:
            directory = pin["path"]
            expected = (pin["manifest_sha256"], pin["records_sha256"])
        else:
            directory = Path(pin["records"]["path"]).parent.as_posix()
            expected = (pin["manifest"]["sha256"], pin["records"]["sha256"])
            if pin["manifest"]["path"] != directory + "/manifest.json":
                raise ContractError("READER_RECEIPT_PAIR")
        manifest, lines, rows = load_bundle(self.root / directory)
        if (sha256(manifest), sha256(lines)) != expected:
            raise ContractError("READER_PIN_MISMATCH")
        if directory not in self.files:
            self.files[directory] = dict(zip(("manifest.json", "records.jsonl"), expected))
            numbered = [(i, line) for i, line in enumerate(lines.splitlines(), 1) if line.strip()]
            for row, (i, line) in zip(rows, numbered, strict=True):
                rid = row["id"]
                if rid in self.rows:
                    raise ContractError("READER_DUPLICATE_RECORD")
                self.rows[rid] = row
                self.locations[rid] = (directory, i, sha256(line))
        return load_json(manifest)

    def of(self, kind):
        return [r for r in self.rows.values() if r["type"] == kind]

    def bind(self, page):
        if digest(self.files) != PINS.get(page):
            raise ContractError(f"READER_SOURCE_REVISION: {page} {digest(self.files)}")
        if any(ref not in self.rows for r in self.rows.values() for ref in r["refs"]):
            raise ContractError("READER_UNKNOWN_REFERENCE")


def verified(root):
    # render_all performs native content replay including upstream and sidecar
    # pins. Nothing reads previously generated pages or saved workspace data.
    pages = render_all(root / "docs/atlas/views/views.json", root)
    q, x, a = (load_json(pages["docs/atlas/views/" + name]["view.json"])
               for name in ("power-posing", "s2-run1", "ajr2001"))
    power = Evidence(root)
    manifest = power.include(q["technical"]["receipt"])
    deps = manifest["input_context"]["dependencies"]
    for pin in [deps["import_bundle"], deps["provisional_map_bundle"], *deps["extraction_receipts"]]:
        power.include(pin)
    power.include(x["technical"]["receipt"])
    power.bind("power-posing")

    audit = Evidence(root)
    for pin in a["technical"]["receipts"].values():
        audit.include(pin)
    audit.bind("ajr2001")
    return (power, q, x), (audit, a)
