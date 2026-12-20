from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from .core import assess, compare, coverage

server = FastMCP(
    "WheelBrief",
    instructions="Check coverage first. Never substitute unrecorded versions or treat file existence as installation success.",
)
READ = ToolAnnotations(
    readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False
)


@server.tool(annotations=READ)
def wheel_coverage(names: list[str] | None = None) -> dict:
    """List counts by package or request exact versions for named packages, platforms, CPython releases, EOL dates and observation time."""
    result = coverage()
    versions = result.pop("versions")
    result["counts"] = {name: len(v) for name, v in versions.items()}
    if names is not None:
        if len(names) > 20:
            raise ValueError("Supply up to 20 canonical package names.")
        result["versions"] = {name: versions.get(name, []) for name in names}
    return result


@server.tool(annotations=READ)
def check_wheels(
    pins: list[str], systems: list[str], through: str, proof: bool = False
) -> dict:
    """Find recorded direct wheel matches for all exact package==version pins, on each platform, supported past YYYY-MM-DD. Set proof for source URLs and filenames. No dependency resolution."""
    return assess(pins, systems, through, proof)


@server.tool(annotations=READ)
def compare_wheels(
    before: list[str], after: list[str], systems: list[str], through: str
) -> dict:
    """Compare two exact pin sets with the same package names. Show newly missing and recovered wheels for specified platforms and support through YYYY-MM-DD. Unknown pins give no verdict."""
    return compare(before, after, systems, through)


def main():
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
