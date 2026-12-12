# Recorded claim extraction (`atlas.extraction`) — M1 Increment B

One claim-extraction run on one real paper, recorded with its packet, checked
against the source, linked to earlier records, and given one declared evidence
check. It points; you judge.

This code never calls a model. A run is executed by a declared runner on a
fixed packet; the code records what came back.

## The run (`tests/atlas/extraction/s2-run1/`)

| | |
| --- | --- |
| Paper | S2, Ranehill et al. (2015), doi:10.1177/0956797614553946 |
| Source bytes | PDF sha256 `4ae91126…1369`, 374,723 bytes: byte-identical to the 2026-10-30 retrieval in the power-posing packet. Not redistributed |
| Extraction | `pdftotext -enc UTF-8` 24.02.0, output sha256 `afc448e6…b3ad` (same as recorded) |
| Instrument | `prompts/1-claim-extraction.txt`, blob `894579a7`, unchanged |
| Run prompt | `run-prompt.txt` (sha256 `182ffff4…`): instrument inputs, no retrieval, two added sections (SOURCE ANCHORS, READ RECORD). Names no paper, author, prior source or result |
| Runner | "Opus 5.5 Extra" on claude.ai, incognito, first attempt: all **operator-stated**, not verified |
| Exposure | The run reports prior exposure to the paper from training data. Independence not established |
| Preflight | The run could not hash the instrument: `INSTRUMENT VERSION UNVERIFIED`. The operator attests the attached file was the pinned one; that is recorded as an attestation |

## Two stages, because the source is not redistributed

**Local** (`python -m atlas.extraction local|local-verify`, needs the private full
output and the PDF): checks both hashes, re-runs pdftotext and checks the
extraction hash, matches every quoted anchor, and writes the public files.
`local-verify` recomputes them and requires every byte to match.

**The CLI is the supported entry point for the local stage.** `python -m atlas.extraction local|local-verify` runs two checks before it writes or compares anything: the parser gate (no SOURCE ANCHORS section, zero anchors, or redacted == full) and the source-overlap refusal below. The checks live in `atlas/extraction/__main__.py`. Calling `atlas.extraction.local` directly from Python is **not** gated.

**Source-overlap refusal.** The output is refused if a block quote (a `> ` line) or any line in the `## SOURCE ANCHORS` section contains 60 or more consecutive characters that also occur in the pdftotext extraction. Both sides are compared after NFC normalization with every run of whitespace collapsed to one space. That is the stricter choice, because line breaks in the extraction cannot hide a copied passage. A run is excused only where it lies inside a declared public excerpt. Two things are excluded from the refusal and recorded as metrics instead:
- the parsed **locator** of an anchor head line (the last ` · ` part when the parser's `PAGE` pattern matches it: `p. N, <section>`);
- **inline** text elsewhere in the output (the run's own analysis), taken as stretches of consecutive lines.

The statement part of a head line and every quote line stay under the refusal. The CLI prints the metrics (count, total characters, longest run) as `source_overlap_metrics_not_refused`. They are not stored in any record, so no committed file changed shape.

**Public** (`build|replay|show`, committed files only; CI replays it): parses the
redacted output, re-checks every published quote against a public excerpt and
every withheld quote's placeholder against its recorded hash, links to earlier
records, and runs the evidence check.

### Source-light publication

- The full output (39,090 bytes; 48 block quotes, about 37% of the article's
  extracted text) stays private. Its sha256 (`6b3b9d6c…`) is pinned.
- `output-redacted.md` is the output with each block quote replaced by its
  sha256 and length, except quotes lying inside an excerpt that is already
  public: four inside the packet's S2-E2/S2-E3, and A2.3, committed here as the
  evidence excerpt (`A2.3-excerpt.txt`, 361 bytes, the exact extraction span).
- Short inline quotations inside the run's own analysis text are kept, the
  longest being the article title (75 characters).
- Anyone with the same PDF can re-run `local-verify`.

## Anchor results

Of 60 SOURCE ANCHORS entries: 48 quotes, 6 cross-references, 5 absence findings,
1 reconstruction. Of the 48 quotes:

| State | n | Meaning |
| --- | --- | --- |
| `MATCH` | 8 | exact substring of the extraction |
| `NORMALIZED_MATCH_ONLY` | 36 | equal after NFC + whitespace collapse (line breaks) |
| `MISMATCH` | 4 | neither; recorded, not repaired |

All 44 located quotes are on the page the run stated. The four mismatches carry
a labelled heuristic diagnostic; on inspection they are text-layer effects:
- A1.2: the run restored a compound hyphen the text layer drops; the run flagged this itself.
- A1.4: the sentence is interrupted by a "Downloaded from…" page stamp in the extraction.
- A2.8 and A2.11: the extraction has soft hyphens (U+00AD) the run omitted.

No dehyphenation, stamp removal or fuzzy matching is applied.

## Links

- **To the reviewed import (run `:3`).** Four anchors (A2.2, A2.10 in S2-E2;
  A2.6, A2.7 in S2-E3) lie inside the passages both model reviews are bound to.
  Each `PassageLink` puts three layers side by side: the paper's statement (the
  anchor), the claim this run audits (its Field 6), and each reviewer's
  decomposition (review parts). The relation is offset containment in the same
  extraction; it says nothing about support. Review disagreement and
  `human_adjudication NOT_RECORDED` are carried as they are.
- **To the historical provisional map.** That map belongs to the citation-network
  run whose target is S1 (Carney et al. 2010). This run's target is S2.
  `CrossMapAlignment`: `DIFFERENT_TARGET_WORKS`, claim identity
  `NOT_THE_SAME_AUDIT_TARGET`. The old map is read from its pinned receipt and
  left unchanged.

## Evidence check `reported-statistics-consistency/1`

Declared target: the run's Field 6 section statement (the testosterone-change
result, t(196) = −1.405, p = .162). Evidence: A2.3, the Results sentence,
testosterone clause.

| Sub-check | Result |
| --- | --- |
| TRANSCRIPTION — every statistic in Field 6 equals the source's | CONSISTENT |
| P_FROM_T — two-tailed p from t and df: [0.16146, 0.16175] vs reported [.1615, .1625] | CONSISTENT |
| T_FROM_CI — t implied by mean and 95% CI: [−1.40498, −1.40439] vs reported [−1.4055, −1.4045]; CI centred on mean | CONSISTENT |

Values are compared as rounding intervals. The t distribution is computed with
the standard library (regularized incomplete beta); tests pin it against scipy
reference values to 1e-10. Not checked: Cohen's d (group sizes are not in the
main text), the data, the choice of test, and whether a non-significant result
shows the absence of an effect.

## Limits

- One run, one model, one paper. Nothing here measures extraction accuracy in
  general, and a consistent arithmetic check does not make the claim true.
- Runner identity and run conditions are the operator's statements.
- The local stage needs poppler 24.02.0 to reproduce the extraction hash.
- Field 4 (downstream uses) is provisional by design: the run had no retrieval.

## Shen run (`tests/atlas/extraction/shen-run1/`)

Second recorded run, on a different paper. The receipt is in `receipt/`. CI
content-replays it. It was built after the batched extraction code change of
handoff Amendment 1: optional links, an evidence check that may be declared
`NOT_RUN`, and the local-stage gate. The S2 receipt was regenerated for that
change, and its pre-change copy is kept in `s2-run1/historical-6c615bc/`.

| | |
| --- | --- |
| Paper | Shen, Ratan, Cai & Leavitt (2016), JCMC 21(4), 312–329, doi:10.1111/jcc4.12159 (the existing Shen Work record) |
| Source bytes | Publisher PDF, sha256 `fe10e433…8b78`, 248,694 bytes, 18 pages. Fetched in a browser on 2026-12-12; a plain curl request got HTTP 403 (bot challenge). HTTP status and content type were not observable and are recorded as NOT_OBSERVED (`tests/atlas/sources/shen/SOURCES.json`). Not redistributed |
| Extraction | `pdftotext -enc UTF-8` 25.03.0, output sha256 `e9a1a4b0…c20c225` (65,438 characters) |
| Instrument | `prompts/1-claim-extraction.txt`, blob `894579a7`, unchanged (same as S2) |
| Run prompt | `run-prompt-v3.txt` (sha256 `33cbc159…`) is v2 plus an OUTPUT FORMAT block that fixes the Markdown layout the parser reads. It does not change what the instrument asks for. `run-prompt.txt` (v2, sha256 `3391a6df…`) differs from S2's v1 in two lines only: the prompting claim is "none supplied to this run" and the reasons for selection are withheld, because the S2 wording ("chosen because its full text is accessible") would be false for Shen |
| Runner | Claude Opus 5.5, Claude incognito chat, new chat. Memory and connectors were off. **Web search could not be disabled** and was available, a departure from the planned no-web condition; the run reports it used no web search. All of this is **operator-stated**, not verified |
| Attempts | Run `:2` is a declared second attempt, made because the output contract was added. Run `:1` (prompt v2; output sha256 `b2df75a5…`, 39,396 bytes) followed the instrument's own plain-text style. The parser cannot read that style, so the run is recorded as FORMAT_NOT_MACHINE_READABLE_UNDER_PARSER_V1. That run is kept private and unedited, and run 2 was not shown it. See `context.json` `run.prior_attempts` |
| Exposure | The run makes no general statement about prior exposure. Its Field 4 records one RECALLED item: a "non-specific recollection" of press coverage in 2016, with no wording. The item is not anchor-eligible. Independence not established |
| Preflight | The run could not hash the instrument: `INSTRUMENT VERSION UNVERIFIED` |

### Source-light publication

- The full output (44,541 bytes, sha256 `d54e50bd…`) stays private. It has 77 block quotes, 9,814 characters in total, about 15% of the extracted text.
- No excerpt of this paper is public yet, so `output-redacted.md` withholds all 77 block quotes, each replaced by its sha256 and length. No evidence excerpt is designated.
- Short inline quotations inside the run's own analysis text are kept. The longest is 167 characters, a sentence from the paper.
- `local-verify` reproduces both public files byte for byte.

### Anchor results

There are 106 SOURCE ANCHORS entries: 77 quotes, 22 cross-references, 3 absence
findings and 4 reconstructions. The 77 quotes break down as follows:

| State | n |
| --- | --- |
| `MATCH` | 10 |
| `NORMALIZED_MATCH_ONLY` | 53 |
| `MISMATCH` | 14 |

All 63 located quotes are on the page the run stated. The 14 mismatches keep
their heuristic diagnostic. In most of them the extraction has a space the
quote lacks; several fall in table and statistics text. They are recorded,
not classified or repaired.

### Receipt, links and evidence check

- Receipt `urn:atlas:extraction:shen-claim-map:2`: 114 records (106 source anchors, 3 Field 6 statements, 2 text comparisons, the claim map, the run and the manifest). Content and strict replay pass under CPython 3.11.18.
- **Import link: `NOT_LINKED`.** The paper's only Atlas imports are the two citation-network runs (Aug 10 raw, Aug 16 quarantined). `claimlink.load_dependency` accepts the Aug 10 receipt unchanged, but it holds no passages, so no anchor can lie inside an imported passage. Linking it would assert a relation with no content.
- **Provisional map: `NOT_APPLICABLE`.** No provisional claim map exists for this paper, so no `CrossMapAlignment` is produced.
- **Evidence check: `NOT_RUN`.** The run's Field 6 states regression coefficients with p-values (−0.008, p < .001; −0.001, p = .059) and no t, df or confidence interval. `reported-statistics-consistency/1` cannot use them unchanged, and it is not adapted to this paper.
- These three declarations are recorded in the manifest's `input_context` and shown by `python -m atlas.extraction show`.
- `local` and `local-verify` now refuse an output the parser cannot read (no SOURCE ANCHORS section, zero anchors, or redacted == full). Run 1's plain-text output is refused this way. Run 2 passes, and `local-verify` still reproduces both public files.

### Source overlap (metrics, measured on the committed redacted outputs)

Both runs pass the refusal: no block quote and no anchor statement or quote line holds 60+ source characters. The metrics are kept separate for inline text and locators. Nothing here was refused.

| Run | Inline: count | total chars | longest | Locators: count | total chars | longest |
| --- | --- | --- | --- | --- | --- | --- |
| S2 | 6 | 452 | 85 | 0 | 0 | 0 |
| Shen run 2 | 10 | 1,066 | 167 | 3 | 181 | 61 |

The three Shen locator runs are in the anchor heads of A1.20, A1.21 and A1.23, whose quotes are `MISMATCH`. Measured line by line they are 60, 60 and 61 characters; a whole-document scan, which does not stop at line ends, gave 62, 61 and 61 for the same places. The locations are the same. The S2 figures were computed from its committed redacted output and the 25.03.0 extraction, which is byte-identical to the pinned 24.02.0 one. S2's `local-verify` was not run, and S2's local-stage files did not change.

### Limits

- One run, one model, one paper. This measures nothing about extraction accuracy and nothing about the paper's correctness.
- No link to earlier records and no evidence check (declared above, with reasons).
- Runner identity and run conditions are the operator's statements. Web search was available to the runner.
- The local stage needs poppler 25.03.0 to reproduce this extraction hash.
- Field 4 is provisional by design: the run had no retrieval.
