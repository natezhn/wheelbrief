"""Run against an installed copy from outside the checkout."""

import asyncio
import json
import shutil
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = (StdioServerParameters(command=sys.executable, args=[sys.argv[1]])
              if len(sys.argv) > 1 else StdioServerParameters(command=shutil.which("wheelbrief-mcp")))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as client:
            await client.initialize()
            tools = (await client.list_tools()).tools
            assert {t.name for t in tools} == {
                "wheel_coverage",
                "check_wheels",
                "compare_wheels",
            }
            assert all(t.annotations.readOnlyHint for t in tools)

            async def call(name, **args):
                r = await client.call_tool(name, arguments=args)
                assert not r.isError, r.content
                return r.structuredContent or json.loads(r.content[0].text)

            assert len((await call("wheel_coverage"))["counts"]) == 20
            assert (
                "2.1.3"
                in (await call("wheel_coverage", names=["numpy"]))["versions"]["numpy"]
            )
            args = dict(systems=["windows-x64", "debian12-x64"], through="2027-01-01")
            r = await call("check_wheels", pins=["numpy==2.1.3"], proof=True, **args)
            assert r["proof"]["numpy==2.1.3"]["url"].startswith("https://pypi.org/")
            r = await call(
                "compare_wheels",
                before=["numpy==2.1.3"],
                after=["numpy==2.5.5"],
                **args,
            )
            assert "3.11.18" in r["before"] and "3.11.18" not in r["after"]
            assert (await call("check_wheels", pins=["numpy==99.0"], **args))[
                "status"
            ] == "incomplete"
            assert (
                await client.call_tool(
                    "check_wheels", arguments={"pins": ["numpy"], **args}
                )
            ).isError
            print(
                "MCP session, tool discovery, source proof, comparison, unknown and invalid input passed"
            )


asyncio.run(asyncio.wait_for(main(), 30))
