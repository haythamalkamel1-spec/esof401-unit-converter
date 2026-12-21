# Sends successful and unsuccessful requests to the app so the dashboard has real data.
# Usage:  .\scripts\generate_traffic.ps1            (default 60 rounds)
#         .\scripts\generate_traffic.ps1 -Rounds 200

param(
    [int]$Rounds = 60,
    [string]$BaseUrl = "http://localhost:5000"
)

$goodRequests = @(
    "/health",
    "/convert?category=distance&value=5&from_unit=km&to_unit=mi",
    "/convert?category=temperature&value=100&from_unit=c&to_unit=f",
    "/convert?category=weight&value=70&from_unit=kg&to_unit=lb"
)
$badRequests = @(
    "/convert?category=distance&value=abc&from_unit=km&to_unit=m",   # 400 not a number
    "/convert?category=volume&value=1&from_unit=l&to_unit=ml",      # 400 unknown category
    "/convert?category=distance&value=1",                           # 400 missing fields
    "/page-that-does-not-exist"                                     # 404
)

$successCount = 0
$errorCount = 0

for ($round = 1; $round -le $Rounds; $round++) {
    foreach ($path in $goodRequests + $badRequests) {
        try {
            Invoke-WebRequest -Uri ($BaseUrl + $path) -UseBasicParsing -ErrorAction Stop | Out-Null
            $successCount++
        } catch {
            $errorCount++
        }
    }
    Start-Sleep -Milliseconds 500
}

Write-Host "Done. Successful responses: $successCount  Error responses: $errorCount"
