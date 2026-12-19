![DataDetective — CSV reconciliation in exact cents](docs/banner.svg)

[![Checks](https://github.com/sale7205/DataDetective/actions/workflows/test.yml/badge.svg)](https://github.com/sale7205/DataDetective/actions/workflows/test.yml)
![Python](https://img.shields.io/badge/Python-3.12--3.14-376998)
[![MCP](https://img.shields.io/badge/MCP-stdio-246b64)](#codex-and-mcp)
[![MIT](https://img.shields.io/badge/license-MIT-56647a)](LICENSE)

Reconcile two CSV exports by business key. DataDetective totals signed amounts in integer cents, flags repeated identifiers and shows each exception’s contribution to the gap.

[Quickstart](#quickstart) · [Benchmark](#benchmark) · [CLI](#cli) · [Codex and MCP](#codex-and-mcp) · [Source](plugin/engine.py)

## Quickstart

Run the self-contained example on macOS or Linux with Git and either uv or Python 3 with pip and venv.

```sh
git clone https://github.com/sale7205/DataDetective.git
cd DataDetective
./run benchmark
```

The first run downloads locked dependencies and sets up a local environment. The launcher installs uv locally if needed. The CLI works without a model or API key.

## Benchmark

### Where did the 5.80 difference come from?

Across **20,003 input rows**, the left export totals 997.20 and the right export totals 1,003.00. Each contribution below uses left minus right.

| Key | Explanation | Contribution |
| --- | --- | ---: |
| `5` | Two rows totaling 0.30 versus one row of 1.10 | −0.80 |
| `other` | Only the right export contains this entry | −2.00 |
| `refund` | Only the left export contains this refund | −3.00 |
| **Total** | **Unexplained remainder of 0.00** | **−5.80** |

A repeated identifier may represent a split transaction. Check the currency, reporting period and meaning of each row before interpreting the difference.

[Raw JSON](benchmark.json) · [Reproduce the fixture](plugin/checks.py)

The benchmark uses synthetic inputs to test deterministic behavior. It does not measure model accuracy.

## CLI

```sh
./run sales.csv ledger.csv invoice_id amount
```

Both inputs must be UTF-8 CSVs with one common key and amount column. Amounts must be signed or unsigned decimals with up to two fraction digits. Integer cents avoid floating-point drift. A balanced bridge means the gap is explained, even when the totals differ.

## Codex and MCP

From the repository root, install the [Codex skill](plugin/skills/data-detective/SKILL.md) and its local MCP server together.

```sh
codex plugin marketplace add "$PWD"
codex plugin add data-detective@data-detective-tools
```

In a new session, try this prompt.

> Use `$data-detective` to reconcile sales and ledger exports by invoice ID. Break down the gap and flag repeated IDs for review.

Use `reconcile` with left and right CSV text, plus key and amount column names. Defaults are id and amount.

Other MCP clients can start the server over stdio with this configuration. Replace the path with the absolute location of your checkout.

```json
{
  "mcpServers": {
    "data-detective": {
      "command": "/absolute/path/to/DataDetective/run",
      "args": [
        "serve"
      ]
    }
  }
}
```

The MCP tools process structured inputs. Use the CLI for local files and the host model for interpretation.

## Development

```sh
./run test
./run benchmark > result.json
diff -u benchmark.json result.json
```

The [test suite](plugin/test_plugin.py) connects a real MCP client over stdio. [CI](.github/workflows/test.yml) also checks that the generated results match the committed benchmark on Linux.
