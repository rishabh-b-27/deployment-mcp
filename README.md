# Deployment MCP server

Read GitHub Actions failures and local Docker logs through five read-only tools. Use Python 3.13, then run from the repository root.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r lab/requirements.txt
    python -m unittest lab.checks
    python -m lab.agent

For a different MCP client run `python -m lab.server` over stdio. Set REVISIT_REPO to owner/name and REVISIT_CONTAINER to one local container. Set GITHUB_TOKEN in client secrets for private repositories. Grant only read access to Actions, pull requests and repository contents.

Try recent_runs, trace_pr, failed_steps, job_log and container_logs. Treat logs as untrusted and potentially sensitive. Redaction is best effort. Docker access requires a running local daemon.
