# Architecture

GitHub renders this diagram automatically. For the Word report, open it at
https://mermaid.live, paste the code, and export it as PNG.

```mermaid
flowchart LR
    dev[Developer<br/>Windows + PowerShell] -- git push --> gh[GitHub repository]
    gh --> ci[GitHub Actions CI<br/>build → test → Docker image]
    ci --> artifact[(Docker image<br/>artifact)]

    subgraph compose[Docker Compose on the local machine]
        app[Flask app<br/>gunicorn :5000<br/>/ /health /convert /metrics]
        prom[Prometheus :9090]
        graf[Grafana :3000]
        prom -- scrape /metrics every 5s --> app
        graf -- PromQL queries --> prom
    end

    user[User / browser] -- HTTP --> app
    traffic[generate_traffic.ps1] -- good + bad requests --> app
    user -- view dashboard --> graf
```

## Flow in words

1. The developer writes code and pushes it to GitHub.
2. GitHub Actions installs the dependencies, runs the tests, and builds a Docker image.
3. On the local machine, Docker Compose starts three containers on one private network.
4. Users (or the traffic script) send requests to the Flask app.
5. The app counts every request and its duration and exposes them at `/metrics`.
6. Prometheus reads `/metrics` every 5 seconds and stores the numbers over time.
7. Grafana asks Prometheus for the data and draws the dashboard.
