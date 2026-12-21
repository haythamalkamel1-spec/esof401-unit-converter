# Word Report Outline (10–15 pages)

| # | Section | Pages | Content |
|---|---------|-------|---------|
| – | Cover page | 1 | Course ESOF401, project title, your name, student ID, professor, date |
| 1 | Introduction | 1 | Problem, goals, tools used (Python, Flask, Docker, Compose, GitHub Actions, Prometheus, Grafana) |
| 2 | Architecture | 1–1.5 | Diagram from `docs/architecture.md` + the 7-step flow |
| 3 | Application | 2 | Endpoints table, conversion logic, error handling (400/404/405/500), JSON logs |
| 4 | Testing | 1 | List of pytest tests and what each group checks + screenshot of results |
| 5 | Containerization | 1.5–2 | Dockerfile and docker-compose.yml explained line by line |
| 6 | CI/CD | 1.5 | Pipeline stages, screenshot of a green run |
| 7 | Monitoring | 2 | Prometheus config, metrics, PromQL queries, dashboard screenshots |
| 8 | Security & reproducibility | 0.5 | `.env` / `.gitignore`, fixed image versions, non-root user |
| 9 | Challenges & lessons learned | 1 | Real problems you met and how you solved them |
| 10 | AI assistance statement | 0.5–1 | From `docs/ai-assistance.md` |
| 11 | Conclusion + references | 0.5 | Summary, GitHub link, documentation links |

## Real screenshots to take (only from your own machine / account)

1. `pytest -v` output in PowerShell showing all tests passed.
2. Web interface: a successful conversion.
3. Web interface: an error message (e.g. value `abc`).
4. `/health` response in the browser.
5. `/convert` error response (400) in the browser or with `curl.exe`.
6. `/metrics` page showing `http_requests_total`.
7. `docker compose ps` showing the 3 containers running.
8. `docker compose logs app` showing JSON logs with INFO and WARNING lines.
9. Prometheus → Status → Targets showing `unit-converter` **UP**.
10. Prometheus graph of `http_requests_total`.
11. Grafana dashboard with the title containing your name and ID, after running `generate_traffic.ps1` (all panels with data).
12. GitHub repository main page.
13. GitHub Actions: the successful run with the 3 jobs (build, test, docker) green.
14. GitHub Actions: the uploaded Docker image artifact.

Tip: add a short caption under each screenshot (Figure 1: ...) and refer to it in the text.
