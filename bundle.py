"""Build the uv MCP bundle and associated registry metadata."""
import hashlib
import json
import tomllib
import zipfile
from pathlib import Path

project = tomllib.loads(Path("pyproject.toml").read_text())["project"]
manifest = json.loads(Path("manifest.json").read_text())
version = project["version"]
assert version == manifest["version"]
repo = project["urls"]["Repository"]
Path("dist").mkdir(exist_ok=True)
bundle = Path("dist/wheelbrief.mcpb")
with zipfile.ZipFile(bundle, "w") as archive:
    for name in ["manifest.json", "NOTICE.txt", "start.py", "wheelbrief/__init__.py",
                 "wheelbrief/core.py", "wheelbrief/server.py", "wheelbrief/data.json.gz"]:
        archive.writestr(zipfile.ZipInfo(name), Path(name).read_bytes())
    runtime = dict(name="wheelbrief", version=version,
                   dependencies=project["optional-dependencies"]["mcp"])
    config = '[project]\nrequires-python = ">=3.11"\n'
    config += "".join(f"{key} = {json.dumps(value)}\n" for key, value in runtime.items())
    archive.writestr(zipfile.ZipInfo("pyproject.toml"), config)

record = {
    "$schema": "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json",
    "name": "io.github.natezhn/wheelbrief",
    "title": "WheelBrief",
    "description": manifest["description"],
    "repository": {"url": repo, "source": "github"},
    "version": version,
    "packages": [{
        "registryType": "mcpb",
        "identifier": f"{repo}/releases/download/v{version}/{bundle.name}",
        "fileSha256": hashlib.sha256(bundle.read_bytes()).hexdigest(),
        "transport": {"type": "stdio"}
    }]
}
Path("server.json").write_text(json.dumps(record, indent=2) + "\n")
