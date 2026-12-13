# Historical S2 extraction receipt from main at 6c615bc

This is the S2 extraction receipt (`urn:atlas:extraction:s2-claim-map:1`) as it was
current on main at 6c615bca3fd019c89a5a8e73001bd79bec4e24e1 (PR #21). It was copied here unchanged, byte for byte,
before the batched extraction code change on branch `atlas/shen-claim-map-1`
(optional links and evidence check, local-stage gate). The current receipt in
`../receipt/` was then regenerated from the same committed inputs.

The only difference is in the `ExtractionManifest`: `executor.code_sha256` for
`build.py` and `__main__.py`. Every other record is byte-identical
(`tests/atlas/test_extraction.py`, `S2RegenerationTests`).

Produced by atlas-extraction 0.1.0 on CPython 3.11.18. It does not replay under the
current code, because it records the earlier code hashes. CI's extraction replay step
reads only `tests/atlas/extraction/*/receipt/`, so this copy is not enrolled.
