"""Build both documentation examples and exercise them with a local rpi host."""

import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent


def build(package):
    output = subprocess.check_output(
        ["cargo", "build", "--locked", "--message-format=json-render-diagnostics", "--manifest-path",
         str(ROOT / package / "Cargo.toml")], text=True, cwd=ROOT,
    )
    for line in output.splitlines():
        item = json.loads(line)
        if (item.get("reason") == "compiler-artifact"
                and item["target"]["name"] == package.replace("-", "_")
                and "cdylib" in item["target"]["crate_types"]):
            return next(f for f in item["filenames"] if f.endswith((".so", ".dll", ".dylib")))
    raise RuntimeError(f"No cdylib for {package}")


def check():
    tool = build("rpi-text-stats")
    provider = build("rpi-demo-provider")
    with tempfile.TemporaryDirectory(prefix="rpi-example-") as directory:
        command = [os.environ.get("RPI_BIN", "rpi"), "--offline", "--local-only",
                   "--no-session", "--extension", provider, "--extension", tool,
                   "--provider", "docs-demo", "--model", "demo", "--tools", "text_stats",
                   "--mode", "json", "-p", "demo"]
        output = subprocess.check_output(
            command, text=True, encoding="utf-8", stdin=subprocess.DEVNULL, cwd=directory,
            env={**os.environ, "RPI_CODING_AGENT_DIR": str(Path(directory) / "agent")},
            timeout=60,
        )
    events = [json.loads(line) for line in output.splitlines() if line.strip()]
    calls = [e for e in events if e["type"] == "tool_execution_end"]
    if len(calls) != 1 or calls[0]["toolName"] != "text_stats" or calls[0]["isError"]:
        raise RuntimeError("Expected one successful text_stats call")
    if calls[0]["result"]["details"] != {"bytes": 10, "scalars": 6, "lines": 1}:
        raise RuntimeError("Unexpected tool result")
    result = events[-1]
    if (result["type"] != "result" or result["outcome"] != "completed"
            or result.get("finalText") != "bytes=10, scalars=6, lines=1"):
        raise RuntimeError("Missing or incorrect final reply")
    print("text_stats OK:", result["finalText"])


if __name__ == "__main__":
    check()
