"""Plan-locked model runs through the Anthropic Messages API (X2, stage 1).

A run plan is written and hashed before the run. It names the model, the output
limit, the inputs (instrument, run prompt, source PDF, each pinned by sha256) and
the order they are sent in. The runner sends exactly those inputs, with no tools
and no system prompt, and records what came back.

What this code records and what it does not:
  - The receipt is written by the runner, not by the model. The model has no
    write path.
  - The model name in the receipt is the one the API response reports. That
    makes the request verifiable ("request verified"), not the execution: no
    claim is made about the provider's internals.
  - The output text and any thinking text are written to a private directory
    outside the repository by default. Only hashes and lengths go in the receipt.
  - The API key is read from the environment and never written.
"""

VERSION = "0.1.0"
PLAN_SCHEMA = "atlas-run-plan/0.1"
RECEIPT_SCHEMA = "atlas-run-receipt/0.1"
