# DataDetective

**Reconcile two CSV exports and explain the difference by key.**

[Quickstart](#quickstart) · [Measured results](benchmark.json) · [Skill](plugin/skills/data-detective/SKILL.md) · [Source](plugin/engine.py) · [MIT](LICENSE)

## Quickstart

From this folder on macOS or Linux, run the bundled example.

```sh
./run benchmark
```

Across 20,003 input rows, the signed gap of −5.80 was fully allocated to changed, left-only and right-only records. A repeated ID was flagged. The [fixture](plugin/checks.py) uses synthetic inputs. These checks exercise deterministic logic. They do not measure live model quality.

## Use your own data

```sh
./run sales.csv ledger.csv invoice_id amount
```

Both inputs must be UTF-8 CSVs with one common key and amount column. Amounts must be signed or unsigned decimals with up to two fraction digits. Integer cents avoid floating-point drift. A balanced bridge means the gap is explained, even when the totals differ.

## Codex skill and MCP server

```sh
codex plugin marketplace add "$PWD"
codex plugin add data-detective@data-detective-tools
```

Start a new session and ask the agent to use `$data-detective`. For another MCP client use the absolute path to `run` as the command and `["serve"]` as arguments. The MCP interface accepts structured data. File handling and local execution belong to the CLI. Your host model supplies the reasoning.

Use reconcile with left and right CSV text, plus key and amount column names. Defaults are id and amount.

Confirm the same currency, reporting window, grain and sign convention. Use a stable business identifier. Report the left total minus the right total, category contributions and duplicate counts. Check that the bridge sums to the gap. Repeated IDs can represent valid split transactions. Do not assume fraud or delete rows.

## Development

Use Python 3 with venv and pip or an existing uv installation. On first launch the script installs uv locally if needed. uv resolves a compatible Python runtime and installs the locked packages. Initial setup needs network access. No model key is required for the CLI.

```sh
./run test
./run benchmark
```

The tests exercise the benchmark, edge cases and a real client connected to the server over stdio. CI runs the suite on Linux and compares benchmark output with the committed report.
