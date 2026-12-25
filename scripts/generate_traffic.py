"""Send successful (200) and invalid (400) requests to the app.

Usage:
    python scripts/generate_traffic.py                 # 30 rounds against localhost:5000
    python scripts/generate_traffic.py --rounds 100
    python scripts/generate_traffic.py --url http://localhost:5000
"""

import argparse
import time
import urllib.error
import urllib.request

GOOD_PATHS = [
    "/",
    "/health",
    "/convert?value=10&from=km&to=mi",
    "/convert?value=0&from=c&to=f",
    "/convert?value=-40&from=f&to=c",
    "/convert?value=70&from=kg&to=lb",
]

BAD_PATHS = [
    "/convert?value=abc&from=km&to=mi",   # not a number
    "/convert?from=km&to=mi",             # missing value
    "/convert?value=10&from=km&to=kg",    # incompatible units
]


def send(url):
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://localhost:5000")
    parser.add_argument("--rounds", type=int, default=30)
    parser.add_argument("--delay", type=float, default=0.3)
    args = parser.parse_args()

    status_counts = {}
    for _ in range(args.rounds):
        for path in GOOD_PATHS + BAD_PATHS:
            status = send(args.url + path)
            status_counts[status] = status_counts.get(status, 0) + 1
        time.sleep(args.delay)

    print("Requests sent by status code:", dict(sorted(status_counts.items())))


if __name__ == "__main__":
    main()
