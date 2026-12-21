"""Start Codex with Revisit for this session only. Run with the lab interpreter."""

import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    command = shutil.which("codex")
    if not command:
        raise SystemExit(
            "Install Codex CLI or use the stdio configuration in lab/README.md."
        )
    config = (
        "mcp_servers.deployments={command="
        + json.dumps(sys.executable)
        + ',args=["-m","lab.server"],cwd='
        + json.dumps(str(ROOT))
        + ',env_vars=["REVISIT_REPO","REVISIT_CONTAINER","GITHUB_TOKEN"]}'
    )
    os.chdir(ROOT)
    os.execv(command, [command, "-c", config, *sys.argv[1:]])


if __name__ == "__main__":
    main()
