<p align="center">
  <h1 align="center">NBER Working Papers Scraper</h1>
  <p align="center">
    Bulk-download NBER Working Papers via their official email delivery service.<br/>
    No paywall bypass. No browser automation. Just HTTP + IMAP.
  </p>
  <p align="center">
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT License"></a>
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.11+-blue.svg" alt="Python 3.11+"></a>
    <a href="https://www.nber.org/papers"><img src="https://img.shields.io/badge/source-nber.org-green.svg" alt="NBER"></a>
  </p>
</p>

---

## Overview

[NBER](https://www.nber.org/) (National Bureau of Economic Research) publishes thousands of influential working papers every year. While direct PDF downloads require institutional access, NBER offers a **free email delivery service** — submit your `.edu` email and a paper ID, and they'll send you the full PDF as an attachment.

This scraper automates both sides of that exchange:

```
nber_request.py          download_from_mail.py
       │                          │
       ▼                          ▼
┌─────────────┐  email   ┌──────────────┐
│  NBER API   │ ──────>  │  Your Inbox  │
│  (request)  │  w/ PDF  │  (IMAP)      │
└─────────────┘          └──────┬───────┘
                                │
                                ▼
                          papers/*.pdf
```

---

## Features

| | Feature | Details |
|---|---------|---------|
| 1 | **Auto-discovery** | Queries NBER's API for the latest papers, prioritizes new-this-week releases |
| 2 | **Batch request** | Sends PDF delivery requests in one run — no manual form filling |
| 3 | **IMAP download** | Connects to any email provider (Gmail, Outlook, university mail) via IMAP SSL |
| 4 | **Incremental** | Skips already-downloaded papers; only processes unread emails |
| 5 | **Auto mark-as-read** | Marks processed emails as read so re-runs don't re-download |
| 6 | **No secrets in code** | Email credentials loaded from environment variables |
| 7 | **Zero dependencies on browsers** | Pure Python — `requests` + `imaplib` (stdlib) |

---

## Quick Start

```bash
git clone https://github.com/lohyeulam-stack/nber-scraper.git
cd nber-scraper
pip install requests
```

**1. Configure your email** in `nber_request.py`:

```python
EDU_EMAIL = "your_email@university.edu"
```

**2. Set IMAP credentials** as environment variables:

```bash
export NBER_EMAIL="your_email@university.edu"
export NBER_PASSWORD="your_app_password"
export NBER_IMAP_SERVER="imap.gmail.com"   # optional, this is the default
```

**3. Run:**

```bash
python nber_request.py        # request papers from NBER
# wait 2-5 minutes for emails to arrive...
python download_from_mail.py  # download PDFs from your inbox
```

---

## How It Works

### Step 1: Request Papers (`nber_request.py`)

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
[3] OK: w34905 - Trade Policy Uncertainty and...
...
Done! Success: 12/12
Check your email for the PDFs.
```

**What happens under the hood:**

1. `GET` the NBER public API → returns JSON with paper IDs, titles, and `newthisweek` flag
2. Filter for new-this-week papers (fallback: 10 most recent)
3. For each paper, `POST` to `back.nber.org/email_paper/` with the paper ID and your `.edu` email
4. NBER's server queues the PDF delivery — you'll receive it in 1–5 minutes

### Step 2: Download from Email (`download_from_mail.py`)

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
[w34905]  [OK] w34905 - 3.2 MB
...
Done! Downloaded: 12 papers
```

**What happens under the hood:**

1. Connect to IMAP server via SSL
2. Search for `UNSEEN` (unread) emails
3. Filter for emails where `From` contains `nber.org`
4. Walk MIME parts, extract `application/pdf` attachments
5. Save to `papers/{paper_id}_{filename}.pdf`
6. Mark email as `\Seen` after successful download

---

## Configuration Reference

### `nber_request.py`

| Variable | Default | Description |
|----------|---------|-------------|
| `EDU_EMAIL` | `""` | Your institutional `.edu` email address |
| `MAX_PAPERS` | `20` | Maximum papers to fetch from the API listing |
| `DELAY` | `2.0` | Seconds between email requests (be respectful) |

### `download_from_mail.py` (environment variables)

| Variable | Default | Description |
|----------|---------|-------------|
| `NBER_EMAIL` | — | Your email address (same as `EDU_EMAIL`) |
| `NBER_PASSWORD` | — | Email password or app-specific password |
| `NBER_IMAP_SERVER` | `imap.gmail.com` | IMAP server hostname |
| `NBER_IMAP_PORT` | `993` | IMAP SSL port |

<details>
<summary><strong>Environment variable setup examples</strong></summary>

**Linux / macOS (bash):**
```bash
export NBER_EMAIL="user@university.edu"
export NBER_PASSWORD="your_app_password"
export NBER_IMAP_SERVER="imap.gmail.com"
```

**Windows (PowerShell):**
```powershell
$env:NBER_EMAIL = "user@university.edu"
$env:NBER_PASSWORD = "your_app_password"
$env:NBER_IMAP_SERVER = "imap.gmail.com"
```

**Windows (CMD):**
```cmd
set NBER_EMAIL=user@university.edu
set NBER_PASSWORD=your_app_password
set NBER_IMAP_SERVER=imap.gmail.com
```

**`.env` file** (gitignored by default):
```
NBER_EMAIL=user@university.edu
NBER_PASSWORD=your_app_password
NBER_IMAP_SERVER=imap.gmail.com
```

</details>

---

## Email Provider Setup

### Gmail

Gmail requires an **App Password** if you have 2FA enabled (which you should):

1. Go to [Google App Passwords](https://myaccount.google.com/apppasswords)
2. Generate a new app password for "Mail"
3. Use the generated 16-character password as `NBER_PASSWORD`

```
NBER_IMAP_SERVER=imap.gmail.com
NBER_IMAP_PORT=993
```

### Outlook / Hotmail

```
NBER_IMAP_SERVER=outlook.office365.com
NBER_IMAP_PORT=993
```

### University / Enterprise Email

Check with your IT department for the correct IMAP hostname. Common patterns:
- `imap.mail.university.edu`
- `imaphz.qiye.163.com` (NetEase Enterprise)
- `imap.exmail.qq.com` (Tencent Enterprise)

---

## Output

```
papers/
  w34907_w34907.pdf     # 2.1 MB
  w34906_w34906.pdf     # 1.8 MB
  w34905_w34905.pdf     # 3.2 MB
  ...
```

---

## Technical Details

| Component | Details |
|-----------|---------|
| **Paper listing API** | `GET https://www.nber.org/api/v1/working_page_listing/contentType/working_paper/_/_/search?limit=N&sort=date_desc` |
| **Email request endpoint** | `POST https://back.nber.org/email_paper/` with form fields: `email`, `paper` (e.g. `w34907`), `submit` |
| **New-this-week detection** | API response includes `newthisweek: true/false` per paper |
| **IMAP filter** | `UNSEEN` search → filter `From` header for `nber.org` |
| **MIME handling** | Walks multipart messages, extracts `application/pdf` parts, handles RFC 2047 encoded filenames |
| **Idempotency** | Downloaded files are never overwritten; processed emails are marked as read |

---

## FAQ

**Q: Do I need an `.edu` email?**
A: Yes. NBER's email delivery service is designed for academic users. It may reject non-institutional addresses.

**Q: How many papers can I request at once?**
A: The default is 20 per run. NBER doesn't enforce a strict limit, but be reasonable — they're a research institution, not a CDN. The built-in 2-second delay between requests is there for a reason.

**Q: The emails haven't arrived yet?**
A: Wait 2–5 minutes. NBER's email queue can be slow during peak hours. If they still haven't arrived after 10 minutes, check your spam folder.

**Q: Can I use this with a non-Gmail provider?**
A: Yes — any email provider with IMAP SSL support works. Just set the `NBER_IMAP_SERVER` and `NBER_IMAP_PORT` environment variables.

**Q: Is this legal?**
A: This tool uses NBER's own official email delivery mechanism. It automates what you would otherwise do manually on their website. Please respect their terms of service and only download papers you need for research.

---

## Disclaimer

This tool automates NBER's official, free email delivery service for academic users. Please:

- Only use with a valid institutional (`.edu`) email
- Don't bulk-download more papers than you need
- Respect the built-in rate limits
- Comply with NBER's [terms of service](https://www.nber.org/terms-of-service)

---

## License

[MIT](LICENSE)
