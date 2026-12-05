"""Endpoint access, run files and cost calculation."""
import hashlib
import json
import os
import statistics
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from getpass import getpass
from pathlib import Path

ENV_FILE = Path(__file__).with_name(".env")
RUNS_DIR = Path("runs") / "01-consistent-media-generation-on-serverless-gpus"


def setup_endpoint():
    """Return the Endpoint URL and token from .env, prompting for anything missing."""
    saved = {}
    if ENV_FILE.is_file():
        saved = dict(line.split("=", 1) for line in ENV_FILE.read_text().splitlines() if "=" in line)
    base = saved.get("BASE_URL") or input("Endpoint HTTPS URL: ")
    token = saved.get("TOKEN") or getpass("Endpoint token: ")
    base = base.strip().rstrip("/").removesuffix("/v1")
    token = token.strip()
    assert base.startswith("https://"), "Paste the Endpoint's https:// URL"
    assert token, "Paste the Endpoint token"
    ENV_FILE.write_text(f"BASE_URL={base}\nTOKEN={token}\n")
    os.chmod(ENV_FILE, 0o600)
    print("Endpoint configured")
    return base, token


def request(base, token, route, body=None, timeout=30):
    """GET (no body) or POST JSON to an Endpoint route; return parsed JSON."""
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(base + route, headers=headers, data=data)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.load(response)


def wait_ready(base, token, deadline_s=600):
    """Poll /v1/models until the model is loaded."""
    deadline = time.monotonic() + deadline_s
    last_error = None
    while time.monotonic() < deadline:
        try:
            models = request(base, token, "/v1/models")
            if models.get("data"):
                return models
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 502, 503, 504):
                raise
            last_error = exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = exc
        time.sleep(2)
    raise TimeoutError(f"Endpoint not ready ({last_error}); check the logs and stop the Endpoint")


def output_dir():
    path = RUNS_DIR / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path.mkdir(parents=True)
    return path


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def asset_record(path):
    data = path.read_bytes()
    return {"file": path.name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def calculate_cost(startup_s, ready_s, latency_s, price_per_hour, counts):
    """Cost per asset at N = fixed run cost / N + marginal cost."""
    rate = price_per_hour / 3600
    marginal = rate * statistics.median(latency_s)
    fixed = rate * (startup_s + ready_s)
    return {
        "marginal_compute_usd": marginal,
        "fixed_run_usd": fixed,
        "projected_compute_usd_per_asset": {str(n): fixed / n + marginal for n in counts},
    }
