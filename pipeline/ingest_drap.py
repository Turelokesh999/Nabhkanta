"""Save a dated copy of the PUBLIC DRAP dashboard (https://sbmurban.org/drap/).

Uses only the addresses the public page itself calls, with no login. It skips the
vehicle-level list on purpose: we check sites, not drivers.

A snapshot is complete or it is not saved, and a saved snapshot is never replaced.

Run:  python pipeline/ingest_drap.py [--out FOLDER]
"""
import argparse
import datetime as dt
import json
import pathlib
import sys
import time

import requests

BASE = "https://admin.sbmurban.org/api/v1/drap/drap/api/"
OUT = pathlib.Path(__file__).resolve().parents[1] / "data" / "raw" / "drap"
PROGRAMME_START = "2025-10-01 00:00:00"  # earliest date the public date picker allows


class SnapshotError(Exception):
    """The dashboard did not give a complete answer."""


def call(session, method, path, body=None, tries=4, pause=0.4):
    """One reply as a dict. Waits longer after each failure, then gives up."""
    for k in range(tries):
        try:
            r = session.request(method, BASE + path, json=body, timeout=45)
            if r.status_code in (200, 201):
                reply = r.json()
                if not any(reply.get(flag) is False for flag in ("status", "Status", "success")):
                    return reply
                error = "the reply says it failed"
            else:
                error = f"HTTP {r.status_code}"
        except (requests.RequestException, ValueError) as e:
            error = type(e).__name__
        if k < tries - 1:
            time.sleep(5 * pause * (k + 1))
    raise SnapshotError(f"{path}: {error} after {tries} tries")


def fetch_snapshot(session, today, pause=0.4):
    """Every listed site with its details, totals and daily log."""
    def ask(method, path, body=None):
        time.sleep(pause)
        return call(session, method, path, body, pause=pause)

    snap = {
        "source": "https://sbmurban.org/drap/",
        "accessed": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "programme_cards": ask("GET", "kipdetails"),
        "dashboard_cards": ask("POST", "center_dumpsiteDetailsCardData", {"state": "all"}),
        "output_cards": ask("POST", "drapCardData", {"state": "all"}),
        "sites": [],
    }
    listing = ask("POST", "dumpsiteList", {"state": "all", "page": 1, "limit": 500})["data"]["data"]
    expected = snap["output_cards"]["data"]["dumpsiteCount"]
    if len(listing) != expected:
        raise SnapshotError(f"{len(listing)} sites listed, but the dashboard total says {expected}")
    for i, row in enumerate(listing, 1):
        key = {"state": row["stateId"], "ulbId": row["ulb_id"], "dumpsiteId": row["Dumpsite_id"]}
        dates = {"fromDateTime": PROGRAMME_START, "toDateTime": f"{today} 23:59:59", **key}
        snap["sites"].append({
            "list_row": row,
            "details": ask("POST", "getDumpsiteDetails", key),
            "cards_since_oct_2025": ask("POST", "dumpsite_card_data", dates),
            "chart_since_oct_2025": ask("POST", "getDumpsiteChartData", dates),
        })
        if i % 10 == 0 or i == len(listing):
            print(f"{i}/{len(listing)} sites")
    return snap


def save_snapshot(snap, path):
    """Write the file. Mode "x" fails if it already exists, so nothing is overwritten."""
    text = json.dumps(snap, ensure_ascii=False, indent=1)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    args = argparse.ArgumentParser(description="Save a dated copy of the public DRAP dashboard.")
    args.add_argument("--out", type=pathlib.Path, default=OUT, help="folder for the snapshot")
    today = dt.date.today().isoformat()
    path = args.parse_args().out / f"drap_{today}.json"
    if path.exists():
        sys.exit(f"{path} already exists and will not be replaced")
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0 (research snapshot)", "Referer": "https://sbmurban.org/drap/"})
    try:
        snap = fetch_snapshot(session, today)
    except SnapshotError as e:
        sys.exit(f"Nothing saved. {e}")
    save_snapshot(snap, path)
    print(f"Saved {len(snap['sites'])} sites to {path} ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
