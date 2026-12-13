# Historical power-posing question receipt from main at 6c615bc

`context.json`, `manifest.json` and `records.jsonl` as they were current on main at
6c615bca3fd019c89a5a8e73001bd79bec4e24e1 (PR #21), copied here unchanged before the batched extraction code change
on branch `atlas/shen-claim-map-1`.

The question context pins the S2 extraction receipt by hash, and the question
manifest records the shared extraction code hashes. Both changed when the S2 receipt
was regenerated. The current `../context.json` and `../receipt/` therefore differ
from this copy only in:
- the two S2 pins (`dependencies.extraction_receipts[0]` manifest and records sha256,
  also echoed in `declared_input_receipts` and `input_context`);
- `executor.shared_code_sha256["extraction/build.py"]`.

Every other record is byte-identical. Produced on CPython 3.13.18 (the current
receipt was rebuilt with the same interpreter). CI's question replay step reads only
`tests/atlas/question/*/receipt/`.
