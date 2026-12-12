# Plan-locked model runs (`atlas.runner`), stage 1

The runner sends one declared packet to the Anthropic Messages API and records what came
back. It replaces "open an incognito chat and paste the prompt" for stage-1 runs.

## What a run is

1. **Plan.** A JSON file (`atlas-run-plan/0.1`) written before the run and committed. It
   pins the model, `max_tokens`, effort, the three inputs by sha256 (instrument, run
   prompt, source PDF) and the order they are sent in. `tools` must be `[]`.
2. **Check.** `python -m atlas.runner check <plan>` validates the plan and the repository
   inputs, and prints the plan's sha256. No network is used.
3. **Run.** `ANTHROPIC_API_KEY=… python -m atlas.runner run <plan> --pdf <private pdf> --out <dir>`
   re-checks every input hash, sends one streamed request (no system prompt, no tools)
   and writes `output.md`, `thinking.txt` (if any) and `receipt.json` to `--out`.
   `--out` must be outside the repository, because the output quotes the source.
4. **Record.** The output then goes through the existing extraction local and public
   stages, like a chat run. Only the redacted output and the receipts are committed.

Exit codes: `0` COMPLETE; `1` recorded but not complete (TRUNCATED, REFUSED,
INCOMPLETE, HTTP_ERROR, NETWORK_ERROR); `2` refused before sending.

## What the receipt says, and what it does not

| Field | Meaning |
| --- | --- |
| `request.body_sha256` | sha256 of the exact JSON body sent. `body_with_inputs_as_hashes` shows its structure with the file contents replaced by their hashes |
| `response.model_reported` | the model name in the API's response. Recorded as reported |
| `attempts` | every attempt. Retries happen only on 429/5xx/529 answered before any output. A failure after streaming starts is recorded and never retried, because a second generation is a new run |
| `verification` | `REQUEST_VERIFIED` (the body is reconstructable from the plan and inputs); execution `NOT_VERIFIED`; independence `NOT_ESTABLISHED` (pretraining exposure is not controlled) |

The receipt is written by the runner. The model has no write path. The API key is read
from the environment and never written; a receipt that would contain it is refused.

## Differences from a chat run

- No claude.ai system prompt.
- Model, output limit and effort are fixed by the plan instead of app defaults.
- No web search: `tools: []` is enforced, where the chat could not disable it.
- Thinking is recorded separately (private, hashed) when the API returns it.

## Committed plans

- `tests/atlas/runner/plans/s2-claim-map-api-1.json`: the S2 packet from chat run `:1`,
  for a chat-versus-API comparison on an identical packet. Not yet run.
- Shen: to be added once run prompt v3 is on main.

## Where runs happen

This repository is public. GitHub Actions artifacts on a public repository are not a
private place for full outputs that quote papers. Until there is a private runner, run
on a local machine and commit only the redacted files.

## Limits

One request per plan; stage 1 only; no parallel stages yet; Anthropic provider only.
The fake-transport tests cover the request shape, streaming, retries, truncation and
key handling; no live request has been made from this repository yet.
