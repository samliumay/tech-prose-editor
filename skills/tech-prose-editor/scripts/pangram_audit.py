#!/usr/bin/env python3
"""Minimal Pangram 4.2 Realtime & Bulk API audit helper for tech-prose-editor.

Reads the API key strictly from PANGRAM_API_KEY in the environment.
Never writes or prints the key.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE_URL = "https://text.external-api.pangram.com"
DEFAULT_MODEL = "pangram-4.2"


def _require_api_key() -> str:
    key = os.environ.get("PANGRAM_API_KEY", "").strip()
    if not key:
        sys.exit("Error: set PANGRAM_API_KEY in the environment (never store keys in files).")
    return key


def _http_json(
    method: str,
    path: str,
    api_key: str,
    payload: dict | None = None,
    timeout: int = 30,
) -> dict:
    url = f"{BASE_URL}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "x-api-key": api_key,
        "Accept": "application/json",
        "User-Agent": "tech-prose-editor-audit/1.0",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:400]
        sys.exit(f"HTTP {exc.code} from {path}: {body}")


def _summarize_result(item_id: str, word_count: int, res: dict) -> dict:
    windows = res.get("windows") or []
    max_hum_score = max((float(w.get("humanizer_score", 0.0)) for w in windows), default=0.0)
    any_humanized = any(bool(w.get("is_humanized", False)) for w in windows)
    cal_confs = [float(w.get("calibrated_confidence", 0.0)) for w in windows]
    mean_conf = sum(cal_confs) / len(cal_confs) if cal_confs else 0.0
    return {
        "id": item_id,
        "words": word_count,
        "verdict": res.get("prediction_short") or res.get("headline") or "?",
        "frac_human": float(res.get("fraction_human", 0.0)),
        "frac_ai_assisted": float(res.get("fraction_ai_assisted", 0.0)),
        "frac_ai": float(res.get("fraction_ai", 0.0)),
        "cal_conf": mean_conf,
        "max_humanizer_score": max_hum_score,
        "any_humanized": any_humanized,
        "windows": len(windows),
    }


def run_realtime(files: list[Path], model: str, poll_sec: float) -> list[dict]:
    api_key = _require_api_key()
    rows: list[dict] = []
    for path in files:
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            continue
        submitted = _http_json(
            "POST",
            "/task",
            api_key,
            {"model": model, "text": text, "public_dashboard_link": False},
        )
        task_id = submitted["task_id"]
        while True:
            state = _http_json("GET", f"/task/{task_id}", api_key)
            stage = state.get("stage", "")
            if stage == "STAGE_SUCCESS":
                res = state.get("result", state)
                rows.append(_summarize_result(path.name, len(text.split()), res))
                break
            if stage == "STAGE_FAILED":
                sys.exit(f"Task {task_id} failed: {state}")
            time.sleep(poll_sec)
    return rows


def run_bulk(files: list[Path], model: str, poll_sec: float) -> list[dict]:
    api_key = _require_api_key()
    items = []
    word_counts: dict[str, int] = {}
    for idx, path in enumerate(files):
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            continue
        item_id = f"{idx:02d}_{path.name}"
        items.append({"id": item_id, "text": text})
        word_counts[item_id] = len(text.split())
    if not items:
        sys.exit("Error: no non-empty input files provided.")

    submitted = _http_json("POST", "/bulk", api_key, {"model": model, "items": items})
    bulk_id = submitted["bulk_id"]

    while True:
        status_resp = _http_json("GET", f"/bulk/{bulk_id}", api_key)
        status = (status_resp.get("status") or "").lower()
        if status in {"succeeded", "completed", "done"}:
            break
        if status in {"failed", "error", "cancelled"}:
            sys.exit(f"Bulk job {bulk_id} failed: {status_resp}")
        time.sleep(poll_sec)

    rows: list[dict] = []
    offset = 0
    limit = 100
    while True:
        page = _http_json("GET", f"/bulk/{bulk_id}/results?offset={offset}&limit={limit}", api_key)
        batch = page.get("items") or page.get("results") or []
        for entry in batch:
            item_id = entry.get("id", f"item_{offset}")
            res = entry.get("result") or entry
            rows.append(_summarize_result(item_id, word_counts.get(item_id, 0), res))
        if len(batch) < limit:
            break
        offset += limit
    return rows


def print_table(rows: list[dict]) -> None:
    header = (
        f"{'ID':<28} {'Words':>5} {'Verdict':<8} {'Human':>7} {'AI-Ast':>7} "
        f"{'AI':>7} {'Conf':>6} {'HumScore':>9} {'Win':>3}"
    )
    print(header)
    print("-" * len(header))
    for r in rows:
        print(
            f"{r['id'][:28]:<28} {r['words']:>5d} {r['verdict']:<8} "
            f"{r['frac_human']:>7.4f} {r['frac_ai_assisted']:>7.4f} "
            f"{r['frac_ai']:>7.4f} {r['cal_conf']:>6.4f} "
            f"{r['max_humanizer_score']:>9.5f} {r['windows']:>3d}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit technical docs with Pangram 4.2.")
    parser.add_argument("mode", choices=["realtime", "bulk"], help="API endpoint to use.")
    parser.add_argument("files", nargs="+", type=Path, help="Markdown/text files to evaluate.")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Model name (default: {DEFAULT_MODEL}).")
    parser.add_argument("--poll", type=float, default=1.5, help="Poll interval in seconds.")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Output JSON.")
    args = parser.parse_args()

    missing = [str(p) for p in args.files if not p.is_file()]
    if missing:
        sys.exit(f"Error: missing files: {', '.join(missing)}")

    rows = (
        run_realtime(args.files, args.model, args.poll)
        if args.mode == "realtime"
        else run_bulk(args.files, args.model, args.poll)
    )
    if args.as_json:
        print(json.dumps(rows, indent=2))
    else:
        print_table(rows)


if __name__ == "__main__":
    main()
