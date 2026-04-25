#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NBER Working Papers email requester.

Fetches the latest paper listing from NBER's public API and sends
PDF-by-email requests for new-this-week papers via back.nber.org.
Requires an institutional (.edu) email address.
"""

import sys
import time
import re

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

import requests

# ============ Config ============
EDU_EMAIL  = "your_email@university.edu"   # must be an .edu address
MAX_PAPERS = 20                            # max papers to fetch from listing
DELAY      = 2.0                           # seconds between requests
# ================================

API_URL = "https://www.nber.org/api/v1/working_page_listing/contentType/working_paper/_/_/search"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

session = requests.Session()


def extract_paper_id(url: str) -> str | None:
    m = re.search(r"/papers/(w\d+)", url)
    return m.group(1) if m else None


def main():
    print("=" * 50)
    print("NBER Working Papers Email Requester")
    print(f"Email: {EDU_EMAIL}")
    print("=" * 50)

    # Fetch paper listing
    print("\nFetching paper listing...")
    resp = session.get(
        API_URL, params={"limit": MAX_PAPERS, "sort": "date_desc"},
        headers=HEADERS, timeout=30,
    )
    papers = resp.json().get("results", [])

    valid_papers = []
    for p in papers:
        paper_id = extract_paper_id(p.get("url", ""))
        if paper_id:
            valid_papers.append({
                "paper_id": paper_id,
                "title": p.get("title", "")[:40],
                "new_this_week": p.get("newthisweek", False),
            })

    new_papers = [p for p in valid_papers if p.get("new_this_week")]
    papers_to_send = new_papers if new_papers else valid_papers[:10]

    print(f"New this week: {len(new_papers)}")
    print(f"Will request:  {len(papers_to_send)}")
    print("-" * 40)

    # Send email requests
    url = "https://back.nber.org/email_paper/"
    success = 0

    for i, p in enumerate(papers_to_send, 1):
        paper_id = p["paper_id"]
        title = p["title"]

        data = {
            "email": EDU_EMAIL,
            "paper": paper_id,
            "submit": "Send Working Paper",
        }

        resp = session.post(url, data=data, headers=HEADERS, timeout=30)

        if "Sent" in resp.text:
            print(f"[{i}] OK: {paper_id} - {title}")
            success += 1
        elif "error" in resp.text.lower():
            err = re.search(r"error-msg[^>]*>([^<]+)", resp.text)
            print(f"[{i}] ERROR: {paper_id} - {err.group(1) if err else 'unknown'}")
        else:
            print(f"[{i}] UNKNOWN: {paper_id}")

        time.sleep(DELAY)

    print("-" * 40)
    print(f"Done! Success: {success}/{len(papers_to_send)}")
    print("Check your email for the PDFs.")


if __name__ == "__main__":
    main()
