#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Download NBER paper PDFs from an IMAP mailbox.

After nber_request.py sends email requests, NBER delivers PDFs as
attachments. This script connects to your IMAP inbox, finds unread
emails from nber.org, saves the PDF attachments, and marks them as read.

Credentials are read from environment variables for security:
  NBER_EMAIL       — your email address
  NBER_PASSWORD    — email password or app-specific password
  NBER_IMAP_SERVER — IMAP server hostname (default: imap.gmail.com)
  NBER_IMAP_PORT   — IMAP port (default: 993)
"""

import sys
import os
import imaplib
import email
from email.policy import default
import re
import time
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

# ============ Config ============
EMAIL       = os.environ.get("NBER_EMAIL", "")
PASSWORD    = os.environ.get("NBER_PASSWORD", "")
IMAP_SERVER = os.environ.get("NBER_IMAP_SERVER", "imap.gmail.com")
IMAP_PORT   = int(os.environ.get("NBER_IMAP_PORT", "993"))

DOWNLOAD_DIR = Path("papers")
# ================================

DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


def save_pdf_from_part(part, paper_id: str) -> bool:
    filename = part.get_filename()

    if not filename:
        filename = f"{paper_id}.pdf"

    if filename.startswith("=?"):
        try:
            from email.header import decode_header
            decoded = decode_header(filename)
            filename = decoded[0][0]
            if isinstance(filename, bytes):
                filename = filename.decode("utf-8")
        except Exception:
            pass

    if not filename.lower().endswith(".pdf"):
        filename = filename + ".pdf"

    filepath = DOWNLOAD_DIR / f"{paper_id}_{filename}"

    if filepath.exists():
        print(f"  [EXISTS] {paper_id}")
        return True

    try:
        data = part.get_payload(decode=True)
        if data:
            filepath.write_bytes(data)
            size = len(data) / 1024 / 1024
            print(f"  [OK] {paper_id} - {size:.1f} MB")
            return True
    except Exception as e:
        print(f"  [ERROR] {e}")

    return False


def process_message(msg, msg_id) -> tuple[int, str]:
    subject = msg.get("Subject", "")
    match = re.search(r"w\d+", subject)
    paper_id = match.group(0) if match else "unknown"

    print(f"[{paper_id}]", end=" ", flush=True)

    downloaded = 0

    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "application/pdf":
                if save_pdf_from_part(part, paper_id):
                    downloaded += 1
    else:
        if msg.get_content_type() == "application/pdf":
            save_pdf_from_part(msg, paper_id)
            downloaded += 1

    return downloaded, paper_id


def main():
    if not EMAIL or not PASSWORD:
        print("Error: Set NBER_EMAIL and NBER_PASSWORD environment variables.")
        print("  export NBER_EMAIL='your@email.edu'")
        print("  export NBER_PASSWORD='your_password'")
        sys.exit(1)

    print("=" * 50)
    print("NBER PDF Downloader (IMAP)")
    print(f"Email:  {EMAIL}")
    print(f"Server: {IMAP_SERVER}:{IMAP_PORT}")
    print("=" * 50)

    print("\nConnecting to email server...")
    mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
    mail.login(EMAIL, PASSWORD)
    print("Login successful!\n")

    mail.select("INBOX")

    status, messages = mail.search(None, "UNSEEN")
    message_ids = messages[0].split()

    if not message_ids:
        print("No unread emails found.")
        mail.logout()
        return

    print(f"Found {len(message_ids)} unread emails, searching for NBER papers...\n")

    downloaded = 0

    for msg_id in reversed(message_ids):
        status, msg_data = mail.fetch(msg_id, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1], policy=default)

        from_addr = msg.get("From", "").lower()
        if "nber.org" not in from_addr:
            continue

        n, paper_id = process_message(msg, msg_id)

        if n > 0:
            downloaded += 1
            mail.store(msg_id, "+FLAGS", "\\Seen")
        else:
            print(f"  [NO PDF] {paper_id}")

        time.sleep(0.3)

    mail.logout()
    print(f"\nDone! Downloaded: {downloaded} papers")


if __name__ == "__main__":
    main()
