#!/usr/bin/env python3
"""
Simple MailHog header analyzer.
Usage: python tools/header_analyzer.py --host http://localhost:8025

This script fetches captured messages from MailHog's API and prints headers
and a basic SPF/DKIM authentication summary. Run locally (not in the Docker
container) or extend into a container with requests installed.
"""

import argparse
import requests
import sys


def analyze_message(item):
    msg_id = item.get('ID') or item.get('Raw', {}).get('Headers', {}).get('Message-ID', '')
    content = item.get('Content', {})
    headers = content.get('Headers', {})
    from_h = headers.get('From', [''])[0]
    to_h = headers.get('To', [''])[0]
    subject = headers.get('Subject', [''])[0]
    auth_results = headers.get('Authentication-Results', headers.get('Authentication-Results', [''])[0])
    received = headers.get('Received', [])

    print('---')
    print(f'ID: {msg_id}')
    print(f'From: {from_h}')
    print(f'To:   {to_h}')
    print(f'Subject: {subject}')
    if auth_results:
        ar = auth_results if isinstance(auth_results, str) else auth_results[0]
        print(f'Authentication-Results: {ar}')
        print('  SPF: ', 'pass' if 'spf=pass' in ar.lower() else ('fail' if 'spf=fail' in ar.lower() else 'unknown'))
        print('  DKIM:', 'pass' if 'dkim=pass' in ar.lower() else ('fail' if 'dkim=fail' in ar.lower() else 'unknown'))
    else:
        print('Authentication-Results: (none)')
    if received:
        print('Received headers:')
        for r in received:
            print('  ' + r)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', default='http://localhost:8025', help='MailHog host (including scheme)')
    args = parser.parse_args()

    url = args.host.rstrip('/') + '/api/v2/messages'
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
    except Exception as e:
        print('Error fetching messages from MailHog API:', e, file=sys.stderr)
        sys.exit(2)

    data = r.json()
    items = data.get('items', [])
    if not items:
        print('No messages found in MailHog')
        return

    for item in items:
        analyze_message(item)


if __name__ == '__main__':
    main()
