from flask import Flask, request, render_template_string
import smtplib
import os

app = Flask(__name__)
SMTP_HOST = os.getenv("SMTP_HOST", "mailhog")
SMTP_PORT = int(os.getenv("SMTP_PORT", 1025))

FORM = """
<!doctype html>
<title>mailforge — Send Test Email</title>
<h2>Send Test Email (lab only)</h2>
<form method=post>
  From: <input name=from value="alice@example.com"><br><br>
  To: <input name=to value="bob@example.com"><br><br>
  Subject: <input name=subject value="mailforge test"><br><br>
  Body:<br><textarea name=body rows=8 cols=70>Hello from mailforge</textarea><br><br>
  <button type=submit>Send</button>
</form>
<p>MailHog UI: <a href="http://localhost:8025" target="_blank">http://localhost:8025</a></p>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        from_addr = request.form['from']
        to_addr = request.form['to']
        subject = request.form['subject']
        body = request.form['body']
        msg = f"From: {from_addr}\r\nTo: {to_addr}\r\nSubject: {subject}\r\n\r\n{body}"
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as s:
            s.sendmail(from_addr, [to_addr], msg)
        return "Sent. Check MailHog at http://localhost:8025"
    return render_template_string(FORM)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
