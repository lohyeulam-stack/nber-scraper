# NBER Working Papers Scraper

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)

A two-step scraper to bulk-download [NBER Working Papers](https://www.nber.org/papers) as PDFs — request papers via NBER's email delivery service, then automatically fetch the attachments from your inbox via IMAP.

---

## Table of Contents

- [How It Works](#how-it-works)
- [Why Email-Based?](#why-email-based)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Output Structure](#output-structure)
- [Technical Notes](#technical-notes)
- [License](#license)

---

## How It Works

NBER provides a free email delivery service for working papers: submit a paper ID and your `.edu` email address at `back.nber.org/email_paper/`, and they send the full PDF as an attachment. This scraper automates both sides of that exchange.

### Step 1: Request papers (`nber_request.py`)

1. Queries the NBER public API to get the latest working paper listing
2. Filters for **new-this-week** papers (falls back to the 10 most recent if none)
3. Sends a POST request to `back.nber.org/email_paper/` for each paper, triggering NBER's email delivery

```
NBER Working Papers Email Requester
Email: user@university.edu
==================================================

Fetching paper listing...
New this week: 12
Will request:  12
----------------------------------------
[1] OK: w34907 - The Macroeconomic Effects of...
[2] OK: w34906 - Immigration and Labor Market...
...
Done! Success: 12/12
Check your email for the PDFs.
```

### Step 2: Download from email (`download_from_mail.py`)

1. Connects to your IMAP mailbox via SSL
2. Searches for **unread** emails from `nber.org`
3. Extracts PDF attachments and saves them to `papers/`
4. Marks processed emails as read

```
NBER PDF Downloader (IMAP)
Email:  user@university.edu
Server: imap.gmail.com:993
==================================================

Connecting to email server...
Login successful!

Found 15 unread emails, searching for NBER papers...

[w34907]  [OK] w34907 - 2.1 MB
[w34906]  [OK] w34906 - 1.8 MB
...
Done! Downloaded: 12 papers
```

---

## Why Email-Based?

NBER papers are behind a paywall — direct PDF URLs require institutional access or a subscription. However, NBER offers **free email delivery** to `.edu` addresses. This scraper leverages that official channel:

- **No paywall bypass** — uses NBER's own intended delivery mechanism
- **No browser automation** — pure HTTP requests + IMAP
- **Respects rate limits** — 2-second delay between requests by default
- **Institutional access only** — requires a valid `.edu` email

---

## Prerequisites

- Python 3.11+
- A valid `.edu` email address (required by NBER's email service)
- IMAP access to your email account

### Gmail users

If using Gmail, you'll need to generate an [App Password](https://support.google.com/accounts/answer/185833) (regular password won't work with 2FA enabled).

### Enterprise / university email

Check with your IT department for the correct IMAP server hostname and port.

---

## Installation

```bash
git clone https://github.com/lohyeulam-stack/nber-scraper.git
cd nber-scraper
pip install requests pypdf
```

---

## Configuration

### `nber_request.py`

Edit the config block at the top of the file:

```python
EDU_EMAIL  = "your_email@university.edu"   # must be an .edu address
MAX_PAPERS = 20                            # max papers to fetch from listing
DELAY      = 2.0                           # seconds between requests
```

### `download_from_mail.py`

Credentials are read from **environment variables** (never hardcode passwords):

```bash
# Linux / macOS
export NBER_EMAIL="your_email@university.edu"
export NBER_PASSWORD="your_password_or_app_password"
export NBER_IMAP_SERVER="imap.gmail.com"    # optional, default: imap.gmail.com
export NBER_IMAP_PORT="993"                 # optional, default: 993

# Windows (PowerShell)
$env:NBER_EMAIL = "your_email@university.edu"
$env:NBER_PASSWORD = "your_password_or_app_password"
$env:NBER_IMAP_SERVER = "imap.gmail.com"
$env:NBER_IMAP_PORT = "993"
```

Or create a `.env` file (gitignored by default):

```
NBER_EMAIL=your_email@university.edu
NBER_PASSWORD=your_password
NBER_IMAP_SERVER=imap.gmail.com
NBER_IMAP_PORT=993
```

---

## Usage

```bash
# Step 1 — request papers from NBER (sends emails)
python nber_request.py

# Step 2 — wait a few minutes for emails to arrive, then download
python download_from_mail.py
```

**Typical workflow:** Run step 1, wait 2–5 minutes for NBER's servers to send the emails, then run step 2.

Both scripts are **incremental** — already-downloaded papers are skipped, and only unread emails are processed.

---

## Output Structure

```
papers/
  w34907_w34907.pdf
  w34906_w34906.pdf
  w34905_w34905.pdf
  ...
```

Each PDF is named `{paper_id}_{original_filename}.pdf`.

---

## Technical Notes

- **NBER API endpoint:** `https://www.nber.org/api/v1/working_page_listing/contentType/working_paper/_/_/search` — returns JSON with paper metadata, supports `limit` and `sort` parameters.
- **Email request endpoint:** `https://back.nber.org/email_paper/` — accepts POST with `email`, `paper` (e.g. `w34907`), and `submit` fields.
- **New-this-week filter:** The API response includes a `newthisweek` boolean field. The scraper prioritizes these papers; if none are new, it falls back to the most recent 10.
- **IMAP search:** Uses `UNSEEN` filter so re-runs only process new emails. Successfully downloaded emails are marked as `\Seen`.
- **Rate limiting:** Default 2-second delay between email requests. Be respectful — NBER is a research institution, not a CDN.

---

## Disclaimer

This tool uses NBER's official email delivery service, which is intended for individual academic use. Please:

- Only use with a valid institutional (`.edu`) email
- Do not bulk-download more papers than you need for research
- Respect NBER's terms of service

---

## License

[MIT](LICENSE) — free to use, modify, and distribute.
