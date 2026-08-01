#!/usr/bin/env python3
"""
Gophish import helper script

This script will create a sending profile, email template, landing page, and group in a running Gophish instance using the Gophish API.

Usage:
  export GOPHISH_API_KEY="<your_api_key>"
  export GOPHISH_URL="http://localhost:3333"
  python tools/gophish_import.py

Notes:
- The script requires GOPHISH_API_KEY (obtain from the Gophish Admin UI) and GOPHISH_URL.
- The sample files must exist under ./gophish/ in the repo (smtp_profile.json, email_template.txt, landing_page.html, users.csv).
- For safety, this script does NOT automatically create a campaign; it creates resources you can pick in the Gophish UI to launch a campaign.
"""

import os
import requests
import json
import sys
from pathlib import Path

GOPHISH_API_KEY = os.getenv('GOPHISH_API_KEY')
GOPHISH_URL = os.getenv('GOPHISH_URL', 'http://localhost:3333')

if not GOPHISH_API_KEY:
    print('ERROR: GOPHISH_API_KEY is not set. Export your API key and try again.')
    sys.exit(1)

HEADERS = {
    'Authorization': f'Bearer {GOPHISH_API_KEY}',
    'Content-Type': 'application/json'
}

BASE = GOPHISH_URL.rstrip('/') + '/api'

GOPHISH_DIR = Path('gophish')


def load_smtp_profile():
    p = GOPHISH_DIR / 'smtp_profile.json'
    if not p.exists():
        print('smtp_profile.json not found in gophish/. Skipping sending profile creation.')
        return None
    return json.loads(p.read_text())


def load_template():
    p = GOPHISH_DIR / 'email_template.txt'
    if not p.exists():
        print('email_template.txt not found in gophish/. Skipping template creation.')
        return None
    raw = p.read_text()
    # Expect first line to be Subject: ...
    lines = raw.splitlines()
    subject = ''
    body_lines = []
    if lines and lines[0].lower().startswith('subject:'):
        subject = lines[0].split(':', 1)[1].strip()
        body_lines = lines[1:]
        # drop leading blank line
        if body_lines and not body_lines[0].strip():
            body_lines = body_lines[1:]
    else:
        body_lines = lines
    body = '\n'.join(body_lines)
    return {'subject': subject, 'text': body, 'html': body}


def load_landing_page():
    p = GOPHISH_DIR / 'landing_page.html'
    if not p.exists():
        print('landing_page.html not found in gophish/. Skipping landing page creation.')
        return None
    return p.read_text()


def load_users():
    p = GOPHISH_DIR / 'users.csv'
    if not p.exists():
        print('users.csv not found in gophish/. Skipping group creation.')
        return None
    items = []
    for i, line in enumerate(p.read_text().splitlines()):
        if i == 0:
            continue
        if not line.strip():
            continue
        parts = [c.strip() for c in line.split(',')]
        email = parts[0]
        first = parts[1] if len(parts) > 1 else ''
        last = parts[2] if len(parts) > 2 else ''
        items.append({'email': email, 'first_name': first, 'last_name': last})
    return items


def post(endpoint, payload):
    url = BASE + endpoint
    try:
        r = requests.post(url, headers=HEADERS, data=json.dumps(payload), timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.RequestException as e:
        print(f'Error POST {url}:', e)
        if getattr(e, 'response', None) is not None:
            try:
                print('Response:', e.response.text)
            except Exception:
                pass
        return None


def main():
    print('Gophish import helper — will create sending profile, template, landing page, and group.')
    smtp = load_smtp_profile()
    template = load_template()
    landing_html = load_landing_page()
    users = load_users()

    created = {}

    if smtp:
        print('\nCreating sending profile...')
        payload = {
            'name': smtp.get('name', 'MailHog SMTP'),
            'host': smtp.get('host', 'mailhog'),
            'username': smtp.get('username', ''),
            'password': smtp.get('password', ''),
            'from_address': smtp.get('from_address', 'no-reply@mailforge.local'),
            'port': smtp.get('port', 1025),
            'use_tls': smtp.get('use_tls', False),
            'skip_verify': smtp.get('ignore_cert_errors', True)
        }
        res = post('/sending_profiles/', payload)
        if res:
            created['sending_profile'] = res
            print('Created sending profile id:', res.get('id'))

    if template:
        print('\nCreating template...')
        payload = {
            'name': 'MailForge Template',
            'subject': template.get('subject', 'MailForge Demo'),
            'text': template.get('text', ''),
            'html': template.get('html', '')
        }
        res = post('/templates/', payload)
        if res:
            created['template'] = res
            print('Created template id:', res.get('id'))

    if landing_html:
        print('\nCreating landing page...')
        payload = {
            'name': 'MailForge Landing',
            'html': landing_html,
            'capture_credentials': False,
            'redirect_url': ''
        }
        res = post('/landing_pages/', payload)
        if res:
            created['landing_page'] = res
            print('Created landing page id:', res.get('id'))

    if users:
        print('\nCreating group...')
        payload = {
            'name': 'MailForge Group',
            'targets': users
        }
        res = post('/groups/', payload)
        if res:
            created['group'] = res
            print('Created group id:', res.get('id'))

    print('\nDone. Created resources:')
    for k, v in created.items():
        print(f' - {k}: id={v.get("id")}')

    print('\nTo launch a campaign, open the Gophish Admin UI (http://localhost:3333), login, and create a new campaign selecting the resources created by this script.')

if __name__ == '__main__':
    main()
