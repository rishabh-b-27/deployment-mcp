import asyncio
import json
import sys
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from lab import diagnostics as d

from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]


class LabTests(TestCase):
    def test_stdio(self):
        async def run():
            params = StdioServerParameters(
                command=sys.executable, args=["-m", "lab.server"], cwd=ROOT
            )
            async with stdio_client(params) as (reader, writer):
                async with ClientSession(reader, writer) as client:
                    await client.initialize()
                    tools = (await client.list_tools()).tools
                    self.assertEqual(len(tools), 5)
                    self.assertTrue(all(t.annotations.readOnlyHint for t in tools))

        asyncio.run(run())

    @patch("lab.diagnostics.github")
    def test_pull_to_job(self, api):
        api.side_effect = [
            {"head": {"sha": "a"}, "merge_commit_sha": "b", "html_url": "pr"},
            [{"filename": "a.py"}],
            {"workflow_runs": []},
            {"workflow_runs": [{"id": 22}]},
            {
                "jobs": [
                    dict(
                        id=45,
                        name="test",
                        html_url="link",
                        conclusion="failure",
                        steps=[dict(name="test api", conclusion="failure")],
                    )
                ]
            },
        ]
        run = d.trace_pr(3)["runs"][0]
        self.assertEqual(d.failed_steps(run["id"])[0]["steps"], ["test api"])
        with self.assertRaises(ValueError):
            d.trace_pr(-1)

    @patch("lab.diagnostics.github")
    def test_failure_before_jobs_start(self, api):
        api.side_effect = [{"jobs": []}, {"html_url": "run", "conclusion": "failure"}]
        self.assertIn("YAML", d.failed_steps(42)[0]["hint"])

    @patch("lab.diagnostics.subprocess.run")
    def test_docker(self, run):
        run.side_effect = [
            SimpleNamespace(stdout="exited exit=1"),
            SimpleNamespace(stdout="failure\nAPI_KEY=secret\nBearer testtoken"),
        ]
        result = d.container_logs(10)
        self.assertIn("failure", result["untrusted_log"])
        self.assertNotIn("secret", str(result))
        self.assertNotIn("testtoken", str(result))
        self.assertEqual(run.call_args.args[0][-1], d.CONTAINER)
        with self.assertRaises(ValueError):
            d.container_logs(1000)
