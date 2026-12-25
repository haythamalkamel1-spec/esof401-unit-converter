# AI Assistance Statement

Tool: **Claude Code** (Anthropic, model Claude Opus 5.5) in the Claude desktop app on Windows, December 2026.

## What the AI assistant did
- Checked the installed software (Python, Git, GitHub CLI, Docker) and the GitHub login state.
- Installed the portable GitHub CLI from the official GitHub release (checksum verified).
- Wrote the application code (`app/`), the HTML/CSS/JavaScript page, the pytest tests,
  `Dockerfile`, `docker-compose.yml`, Prometheus and Grafana configuration, the CI workflow,
  the traffic and monitoring-check scripts, and this documentation.
- Ran the tests locally, ran the site and tested it in a browser (desktop and mobile width),
  and fixed a logging issue found by the tests.
- Created the GitHub repository with GitHub CLI, pushed the code, and followed the GitHub
  Actions run.

## What the student did
- Gave the requirements and approved the work.
- Logged in to GitHub in the browser (the assistant never saw a password or token).
- *(Add here everything you reviewed, changed or ran yourself.)*

## Honesty note
Docker was not installed on the development laptop, so the Docker / Prometheus / Grafana stack
was verified inside GitHub Actions (job `package`), not on the laptop. All screenshots and test
outputs in `docs/screenshots/` come from real runs.
