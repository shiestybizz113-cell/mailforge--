#!/usr/bin/env python3
import smtplib
import argparse
import os

SMTP_HOST = os.getenv("SMTP_HOST", "mailhog")
SMTP_PORT = int(os.getenv("SMTP_PORT", 1025))

parser = argparse.ArgumentParser(description="Send test email to MailHog")
parser.add_argument("--from", dest="from_addr", default="automation@example.com")
parser.add_argument("--to", dest="to_addr", default="target@example.com")
parser.add_argument("--subject", dest="subject", default="mailforge automated test")
parser.add_argument("--body", dest="body", default="Hello from mailforge automation")
args = parser.parse_args()

msg = f"From: {args.from_addr}\r\nTo: {args.to_addr}\r\nSubject: {args.subject}\r\n\r\n{args.body}"
with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as s:
    s.sendmail(args.from_addr, [args.to_addr], msg)
print("Email sent to MailHog")
