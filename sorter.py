#!/usr/bin/env python3
"""
Looks up BPMs via the osu! API v2 (free, no premium needed),
then outputs a CSV sorted by BPM.

Setup (one-time, free):
  1. Go to https://osu.ppy.sh/home/account/edit#oauth
  2. Click "New OAuth Application", set callback URL to http://localhost
  3. Add to a .env file:
       OSUAPIKEY=your_client_secret
       OSUAPIKEY_ID=your_client_id

Usage:
    pip install requests python-dotenv
    python bpm_lookup.py "My YouTube Music Library.csv"
"""

import csv
import os
import re
import sys
import time
import requests
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID     = os.getenv("OSUAPIKEY_ID")
CLIENT_SECRET = os.getenv("OSUAPIKEY")

INPUT_FILE  = sys.argv[1] if len(sys.argv) > 1 else "My_YouTube_Music_Library.csv"
OUTPUT_FILE = "songs_sorted_by_bpm.csv"


def get_token() -> str:
    resp = requests.post(
        "https://osu.ppy.sh/oauth/token",
        json={
            "client_id":     CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "grant_type":    "client_credentials",
            "scope":         "public",
        },
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def clean_title(name: str) -> str:
    """Strip YouTube-style suffixes that hurt search accuracy."""
    name = re.sub(r"\[Official.*?\]", "", name, flags=re.I)
    name = re.sub(r"\(Official.*?\)", "", name, flags=re.I)
    name = re.sub(r"\[MV\]|\(MV\)|【MV】", "", name, flags=re.I)
    name = re.sub(r"【.*?】", "", name)
    name = re.sub(r"\(.*?[Cc]over.*?\)|\[.*?[Cc]over.*?\]", "", name)
    name = re.sub(r"(Lyrics|lyric video|Full|HD)", "", name, flags=re.I)
    return name.strip(" -·|/")


def lookup(title: str, token: str) -> dict:
    query = clean_title(title)
    try:
        resp = requests.get(
            "https://osu.ppy.sh/api/v2/beatmapsets/search",
            headers={"Authorization": f"Bearer {token}"},
            params={"q": query},
            timeout=8,
        )
        if resp.status_code == 401:
            return {"bpm": "EXPIRED", "artist": "", "title": "", "url": ""}
        resp.raise_for_status()
        results = resp.json().get("beatmapsets", [])
        if results:
            hit = results[0]
            bpm = hit.get("bpm")
            beatmaps = hit.get("beatmaps", [])
            url = beatmaps[0].get("url", "") if beatmaps else ""
            return {
                "bpm":    int(round(float(bpm))) if bpm else None,
                "artist": hit.get("artist", ""),
                "title":  hit.get("title", ""),
                "url":    url,
            }
    except Exception as e:
        print(f"  [warn] {e}")
    return {"bpm": None, "artist": "", "title": "", "url": ""}


def main():
    if not CLIENT_SECRET:
        print("ERROR: OSUAPIKEY not set. Add it to a .env file:\n  OSUAPIKEY=your_client_secret\n  OSUAPIKEY_ID=your_client_id")
        sys.exit(1)
    if not CLIENT_ID:
        print("ERROR: OSUAPIKEY_ID not set. Add it to your .env file.")
        sys.exit(1)

    print(f"Reading {INPUT_FILE}...")
    songs = []
    with open(INPUT_FILE, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            name = row.get("Track name", "").strip()
            if name:
                songs.append(name)

    print(f"Found {len(songs)} tracks. Getting token...")
    token = get_token()
    print("Token OK. Looking up BPMs...\n")

    results = []
    for i, name in enumerate(songs, 1):
        hit = lookup(name, token)

        if hit["bpm"] == "EXPIRED":
            token = get_token()
            hit = lookup(name, token)

        bpm = hit["bpm"]
        matched = f"{hit['artist']} - {hit['title']}" if hit["artist"] else ""
        status = f"{bpm} BPM  ({matched})" if bpm else "not found"
        print(f"[{i:>3}/{len(songs)}] {name[:45]:<45} → {status}")
        results.append({
            "Track":          name,
            "BPM":            bpm or "",
            "Matched Artist": hit["artist"],
            "Matched Title":  hit["title"],
            "URL":            hit["url"],
        })
        time.sleep(0.1)

    # Sort: known BPMs ascending, unknowns at the bottom
    results.sort(key=lambda r: (r["BPM"] == "", r["BPM"] or 0))

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Track", "BPM", "Matched Artist", "Matched Title", "URL"])
        writer.writeheader()
        writer.writerows(results)

    found = sum(1 for r in results if r["BPM"] != "")
    print(f"\nDone! {found}/{len(songs)} BPMs found → {OUTPUT_FILE}")


if __name__ == "__main__":
    main()