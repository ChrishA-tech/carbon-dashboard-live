"""Live GB carbon intensity summary for the interactive dashboard."""
from __future__ import annotations
import argparse, json, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

INTENSITY_URL = "https://api.carbonintensity.org.uk/intensity"
GENERATION_URL = "https://api.carbonintensity.org.uk/generation"

class SourceError(RuntimeError): pass

def fetch(url, retries=3):
    last = None
    for a in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "carbon-dashboard-live/1.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            last = e
            if a < retries - 1: time.sleep(0.5 * 2 ** a)
    raise SourceError(f"live carbon fetch failed for {url}: {last}")

def summarise(intensity, generation):
    try:
        row = intensity["data"][0]; mix = generation["data"]["generationmix"]
    except (KeyError, IndexError, TypeError) as e:
        raise SourceError(f"schema drift in carbon API response: {e}")
    renewable = sum(m["perc"] for m in mix if m["fuel"] in ("wind", "solar", "hydro", "biomass"))
    return {"period_from": row["from"], "period_to": row["to"],
            "forecast_gco2_kwh": row["intensity"]["forecast"],
            "actual_gco2_kwh": row["intensity"]["actual"],
            "index": row["intensity"]["index"],
            "forecast_error_gco2_kwh": (row["intensity"]["actual"] - row["intensity"]["forecast"])
                if row["intensity"]["actual"] is not None else None,
            "renewable_share_percent": round(renewable, 1),
            "generation_mix": sorted(mix, key=lambda m: -m["perc"])}

def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument("--out", default="outputs/summary.json")
    args = p.parse_args(argv)
    try:
        result = summarise(fetch(INTENSITY_URL), fetch(GENERATION_URL))
    except SourceError as e:
        print(f"error: {e}", file=sys.stderr); return 1
    summary = {"sources": [INTENSITY_URL, GENERATION_URL],
               "retrieved_at_utc": datetime.now(timezone.utc).isoformat(), **result}
    out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(result, indent=2)); return 0

if __name__ == "__main__":
    raise SystemExit(main())
