# Historical S2 extraction receipt from branch head 37b63cb

The S2 receipt (`urn:atlas:extraction:s2-claim-map:1`) as committed at 37b63cbff0490b47f16b937955d1e434151c957d on
`atlas/shen-claim-map-1`, copied unchanged. The earlier copy of the receipt from main is in
`../historical-6c615bc/`.

The current `../receipt/` was regenerated after the local-stage source-overlap check was
added to `atlas/extraction/__main__.py`. Only the `ExtractionManifest`'s
`executor.code_sha256["__main__.py"]` differs; every other record is byte-identical.
`local.py` and `anchor-verification.json` are unchanged. This copy does not replay under the
current code and is not in CI's `tests/atlas/extraction/*/receipt/` glob.
