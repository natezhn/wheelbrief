# WheelBrief

**Which Python targets would lose a prebuilt wheel after this upgrade?** Compare exact package versions across Linux, Windows and macOS. Get a compact answer with optional links and filenames. Runs locally via MCP or CLI. No API key, telemetry or per-query network request.

## Check Python wheel compatibility before a dependency upgrade

[Official MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.natezhn%2Fwheelbrief/versions/latest) · [Release and checksums](https://github.com/natezhn/wheelbrief/releases/tag/v0.1.0) · [Agent Skill](skills/wheelbrief/SKILL.md)

Choose one client setup below. Both use [uv](https://docs.astral.sh/uv/) to launch the local MCP server. Initial setup downloads the published wheel and dependencies.

**Codex**

```sh
codex mcp add wheelbrief -- uvx --from 'wheelbrief[mcp] @ https://github.com/natezhn/wheelbrief/releases/download/v0.1.0/wheelbrief-0.1.0-py3-none-any.whl' wheelbrief-mcp
```

**Claude Code**

```sh
claude mcp add --transport stdio wheelbrief -- uvx --from 'wheelbrief[mcp] @ https://github.com/natezhn/wheelbrief/releases/download/v0.1.0/wheelbrief-0.1.0-py3-none-any.whl' wheelbrief-mcp
```

**Optional Agent Skill**

The [skill](skills/wheelbrief/SKILL.md) explains when to use `compare_wheels`, how to interpret the result and how to run a CLI example without configuring MCP. Review the instructions before installing.

```sh
npx skills add natezhn/wheelbrief --skill wheelbrief
```

The third-party [skills CLI](https://skills.sh/docs/faq) collects anonymous installation metrics by default. Set `DISABLE_TELEMETRY=1` to opt out. WheelBrief sends no usage data.


## Install for an agent

Download [wheelbrief.mcpb](https://github.com/natezhn/wheelbrief/releases/download/v0.1.0/wheelbrief.mcpb) and open it in a client supporting MCPB 0.4 with the uv runtime. Initial setup needs network access for dependencies.

For other stdio clients, use this configuration with [uv](https://docs.astral.sh/uv/) installed.

```json
{
  "mcpServers": {
    "wheelbrief": {
      "command": "uvx",
      "args": [
        "--from",
        "wheelbrief[mcp] @ https://github.com/natezhn/wheelbrief/releases/download/v0.1.0/wheelbrief-0.1.0-py3-none-any.whl",
        "wheelbrief-mcp"
      ]
    }
  }
}
```

Try asking your agent

> Compare numpy==2.1.3 with numpy==2.5.5 for Debian 12 x64 and Windows x64 through 2027-01-01. Which Python versions lose a wheel? Show me the files for one supported target.

The snapshot shows **3.11.18 loses coverage** on both systems. Versions 3.14.11 and 3.15.3 gain coverage.

| Tool | Use |
| --- | --- |
| wheel_coverage | Get package counts, target IDs and projected support dates. Pass names such as ["numpy"] for exact versions. |
| check_wheels | Supply pins, systems and through. Set proof to true for source links, timestamps and wheel filenames. |
| compare_wheels | Supply before and after lists with identical package names, systems and through. Returns new and resolved gaps. |

## CLI

Use Python 3.11 or later in a virtual environment. The CLI has no runtime dependencies.

```sh
python -m pip install https://github.com/natezhn/wheelbrief/releases/download/v0.1.0/wheelbrief-0.1.0-py3-none-any.whl
wheelbrief coverage
wheelbrief compare --system debian12-x64 --system windows-x64 --through 2027-01-01 --before numpy==2.1.3 --after numpy==2.5.5
wheelbrief check --system debian12-x64 --through 2029-12-31 --proof numpy==2.5.5 orjson==3.13.0
```

## What the preview covers

Snapshot from December 20, 2026 UTC. 572 releases, six standard CPython patch versions, four profiles. The support date must fall strictly before projected end of life. A new release is required to update the data.

- debian12-x64 (glibc 2.36), musl12-x64 (musl 1.2), mac14-arm64, windows-x64
- aiohttp, beautifulsoup4, duckdb, grpcio, lxml, matplotlib, numpy, orjson, pandas, pillow, polars, pyarrow, pydantic-core, requests, scikit-learn, scipy, tiktoken, tokenizers, torch, uvloop

Use 1–20 exact numeric pins, one per package. Missing pins produce an incomplete result. File matches use wheel tags and Requires-Python from non-yanked wheels uploaded since January 2024. Older files may be absent. Matches do not guarantee installation. Check transitive dependencies, native libraries and actual runtime behavior separately in CI.

[PyPI Simple API](https://docs.pypi.org/api/index-api/) and [endoflife.date](https://endoflife.date/python) supply the underlying facts. See [notice and usage terms](NOTICE.txt). No inspected distribution is installed or bundled. Your MCP client or model provider may process the pins you send.

[Request a missing package or report a mismatch](https://github.com/natezhn/wheelbrief/issues/new). Include only public package pins, target profile and expected result. Leave private lockfiles and credentials out.

## Related local tools

- [BatchBrief](https://github.com/natezhn/batchbrief) · Plan paginated searches under an API rate limit
- [BucketBrief](https://github.com/natezhn/bucketbrief) · Compare Cloudflare R2 and Backblaze B2 storage costs
