# mailforge — local email lab

Self-contained lab for testing and learning email flows using MailHog and a small Flask demo app.

Requirements
- Docker & Docker Compose

Quick start
1. Build and run:
   docker compose up --build

2. Open the demo app: http://localhost:5000 and send a test email.
3. View captured emails in MailHog: http://localhost:8025

Header analyzer
To run the simple header analyzer (locally):

  pip install -r tools/requirements.txt
  python tools/header_analyzer.py --host http://localhost:8025

Notes
- This environment is for LAB/LEARNING only. Do NOT send real phishing emails to people.
- Keep the network isolated when running tests to avoid accidental external delivery.
