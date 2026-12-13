# Offline Research Atlas

Run from the repository root with Python 3.11 and the standard library.

```
python -m atlas.reader build
python -m atlas.reader check
python -m atlas.view check-all
python -m unittest discover -s tests/atlas
```

Open a generated index.html directly. Power posing includes the linked S2
extraction. AJR opens the imported paper audit. Each page includes a source
index with native states, line hashes, references and both receipt hashes.
No assets are fetched. Without scripts, follow fragment links or scroll.
With scripts, filter entries and export the selected view. Retain the HTML
for the complete reader and the repository for replay.

## Reproduction boundary

The reader calls atlas.view.pages.render_all in memory. The existing
verifiers replay committed receipts and their declared dependencies, including
pinned sidecars. The reader never consumes a tracker, saved HTML, saved
view.json, private archive or PDF. It reuses the native bundle loader only
after verification and rechecks both byte hashes against the verified pins.
It displays selected fields, native states and existing short public excerpts.
No new record kinds, scientific decisions or grading rules are introduced.

The displayed revision is the source commit for the receipts. Using the
current HEAD would make committing a build invalidate that very build.
The reader binds that revision to a digest of each page's directory-to-file
SHA-256 mapping. For an intentional input update, first review and commit
the receipts separately. Confirm the checkout matches that source revision,
review the old and new file hashes, then update REVISION and the corresponding
PINS in atlas/reader/receipts.py. The revision mismatch error reports the
computed digest. Never refresh pins to silence a verification failure.
This is a reproducibility check, not a signature.

A recorded textual match, a verified request, execution, and scientific
support are distinct. A reference in a native record is a locator. A
documented evidence mapping establishes which passage was cited. Its
substantive interpretation can remain unresolved. Model review labels
retain their original scope. No ranking or vote aggregation is performed.

Start at docs/atlas/reader/index.html. Keep the generated directories together
to navigate between investigations. The Browse filter runs entirely locally.
Individual pages also work alone apart from the return link to Browse.

Shen uses the extraction verifier directly. The directory is shen-run1,
but the operative record is run :2. The claim map retains the producer's
native labels. Embedded quotations in its table are suppressed. The reader
checks each withheld anchor against the hash in the pinned redaction and
does not expose diagnostics. Non-quote anchors retain NOT_APPLICABLE.
There is no evidence-check record in this run. No new audit, downstream
coverage, or policy assessment is implied.
