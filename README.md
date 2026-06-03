# Hartwell Midyear Report

Generate a midyear asset allocation and exposure report for the Hartwell family's second generation.

## Overview

This tool automates the production of a simplified, presentation-ready wealth overview from source data that would otherwise require manual extraction, copy-pasting, and reformatting. It ingests a dense internal midyear report, annual wealth history from Google Sheets, and a current asset register, then generates a polished HTML deck tailored for second-generation family members who need a clear, high-level picture without the operational detail.

The pipeline eliminates transcription errors, surfaces the key points from each source, and leaves humans free to focus on analysis and judgment rather than data wrangling.

## Technology

- **Python 3.13** — managed with [uv](https://docs.astral.sh/uv/)
- **Anthropic Claude** — LLM inference and validation (default: `claude-haiku-4-5-20251001`)
- **Pydantic** — data modelling and validation
- **Click** — CLI
- **Rich / Loguru** — output formatting and logging

### Module structure

```
src/midyear/
├── cli/           Command-line interface (midyear and dev entry points)
├── common/        Shared utilities — logging, settings, LLM helpers
├── integrations/  Mocked external data sources (Notion, Google Docs, asset register)
└── report/
    ├── pipeline/  Three parallel data pipelines (wealth_history, assets, notion_report)
    ├── deck_builder.py   Assembles pipeline outputs into a DeckData model
    └── generator.py      Renders DeckData to HTML
```

Each pipeline follows the same four stages:

| Stage | Description |
|-------|-------------|
| **Fetch** | Pull raw data from mocked integrations |
| **Clean** | Deterministic normalisation — remove excess columns, extract sections |
| **Infer** | LLM extraction or summarisation where needed |
| **Validate** | LLM sanity-check before data reaches humans |

## Setup

**Prerequisites:** [uv](https://docs.astral.sh/uv/) must be installed.

```sh
git clone <repo>
cd midyear
uv sync
```

Copy the example environment file and add your API key:

```sh
cp .env.example .env
# Edit .env and set ANTHROPIC_API_KEY
```

To run without an API key (all LLM calls mocked):

```sh
uv run midyear generate --mock
```

## Configuration

Settings are loaded from environment variables or a `.env` file in the project root.

| Variable | Default | Description |
|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | *(none)* | Anthropic API key — required for live LLM calls |
| `LLM_MODEL` | `claude-haiku-4-5-20251001` | Claude model used for inference and validation |
| `MOCK_LLM` | `true` | When `true`, LLM calls return stub responses (no API key needed) |
| `USE_LOCAL_LLM` | `false` | Route LLM calls through a local `claude -p` subprocess instead of the API |
| `LOG_LEVEL` | `INFO` | Logging verbosity (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |

**LLM response cache:** Responses are cached in `.llm_cache/` keyed on a SHA-256 hash of the prompt. Repeated runs with identical prompts hit the cache without an API call.

## Usage

### `midyear` — main CLI

```
midyear generate [OPTIONS]
```

Run all three data pipelines and generate the HTML deck.

| Option | Default | Description |
|--------|---------|-------------|
| `--data PATH` | `design/deck-data.json` | Base deck-data.json (layout and static content) |
| `--output PATH` | `output/report.html` | Path for the generated HTML file |
| `--mock` | *(off)* | Skip all pipelines and render `mock_data/deck-data.json` as-is |

```sh
# Live run (requires ANTHROPIC_API_KEY or MOCK_LLM=true)
uv run midyear generate

# Render mock data directly — no pipelines, no API key needed
uv run midyear generate --mock

# Custom paths
uv run midyear generate --data custom/data.json --output output/my-report.html
```

### `dev` — developer utilities

```
dev random [OPTIONS]
```

Generate a report with all numeric values randomised ±10%. Useful for demos and screenshots where real figures should not be shown.

| Option | Default | Description |
|--------|---------|-------------|
| `--data PATH` | `design/deck-data.json` | Path to deck-data.json |
| `--output PATH` | `output/report-random.html` | Path for the generated HTML file |
| `--seed INT` | *(none)* | Random seed for reproducibility |

```sh
uv run dev random
uv run dev random --seed 42
```

## CI

Two GitHub Actions workflows run automatically on this repository.

### Tests (`test.yml`)

Runs on every push and pull request targeting `main`. Installs dependencies with uv, then runs ruff (linting), mypy (type checking), and pytest in sequence. A PR cannot be considered ready to merge if this workflow fails.

### Security Checks (`security-check.yml`)

Runs on every push to any branch, on a weekly schedule (Mondays 09:00 UTC), and can be triggered manually. Runs two tools against the codebase:

- **pip-audit** — scans dependencies for known CVEs
- **bandit** — static analysis for common Python security issues (medium and high severity)

The weekly schedule ensures newly disclosed vulnerabilities are caught even when the codebase is not actively changing.

## Design

The `design/` directory contains the reference materials used to build the HTML template:

- `DESIGN_SPEC.md` — typography, colour palette, layout rules
- `GENERATION_GUIDE.md` — how deck-data.json maps to the HTML output
- `deck-data.json` — canonical example data
- `Hartwell Mid-Year Review (standalone).html` — the target output the generator replicates
