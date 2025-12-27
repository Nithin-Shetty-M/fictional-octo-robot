# app.py
# Flask-based WhatsApp Birthday Wisher (SQLite, Localhost)

# ================= app.py (Email Birthday Wisher – Flask + SQLite) =================
from flask import Flask, render_template, request, redirect, jsonify
import sqlite3
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__)
DB = 'birthdays.db'

# ---------------- Database ----------------
def get_db():
    return sqlite3.connect(DB)

def init_db():
    with get_db() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS birthdays (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            day INTEGER,
            month INTEGER,
            gender TEXT
        )''')

init_db()

# ---------------- Email Config ----------------
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
SENDER_EMAIL = '230841@sdmcujire.in'
SENDER_PASSWORD = 'vovl ubgl acsw pvem'

# ---------------- Routes ----------------
@app.route('/')
def index():
    with get_db() as con:
        rows = con.execute('SELECT * FROM birthdays').fetchall()
    return render_template('index.html', birthdays=rows)

@app.route('/add', methods=['POST'])
def add():
    data = request.form
    with get_db() as con:
        con.execute('INSERT INTO birthdays (name,email,day,month,gender) VALUES (?,?,?,?,?)',
                    (data['name'], data['email'], data['day'], data['month'], data['gender']))
    return redirect('/')

@app.route('/delete/<int:id>')
def delete(id):
    with get_db() as con:
        con.execute('DELETE FROM birthdays WHERE id=?', (id,))
    return redirect('/')

@app.route('/today')
def today():
    now = datetime.now()
    with get_db() as con:
        rows = con.execute('SELECT * FROM birthdays WHERE day=? AND month=?',
                           (now.day, now.month)).fetchall()
    return render_template('today.html', birthdays=rows)

@app.route('/send', methods=['POST'])
def send():
    selected = request.json['selected']

    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.starttls()
    server.login(SENDER_EMAIL, SENDER_PASSWORD)

    for person in selected:
        name = person['name']
        email = person['email']
        gender = person['gender']

        if gender == 'male':
            email_html = f"""
            <html>
            <body style='font-family:Arial;background:#f4f6f8;padding:20px;'>
              <div style='max-width:600px;margin:auto;background:#ffffff;border-radius:8px;padding:25px;'>
                <h2 style='color:#2c3e50;'>🎉 Happy Birthday {name}! 🎂</h2>
                <p style='font-size:15px;color:#333;'>Hope your day is filled with laughter, good vibes, and memorable moments.</p>
                <p style='font-size:15px;color:#333;'>May this year bring you success, health, and exciting opportunities ahead.</p>
                <hr style='margin:20px 0;'>
                <p style='color:#555;'>Warm wishes,<br><b>Your Birthday Bot</b></p>
              </div>
            </body>
            </html>
            """
        else:
            email_html = f"""
            <html>
            <body style='font-family:Arial;background:#fdf2f8;padding:20px;'>
              <div style='max-width:600px;margin:auto;background:#ffffff;border-radius:8px;padding:25px;'>
                <h2 style='color:#8e44ad;'>🎉 Happy Birthday {name}! 🎂</h2>
                <p style='font-size:15px;color:#333;'>Wishing you a beautiful day filled with smiles, joy, and love.</p>
                <p style='font-size:15px;color:#333;'>May the coming year bring happiness, success, and wonderful surprises.</p>
                <hr style='margin:20px 0;'>
                <p style='color:#555;'>With warm wishes,<br><b>Your Birthday Bot</b></p>
              </div>
            </body>
            </html>
            """

        msg = MIMEMultipart('alternative')
        msg['From'] = SENDER_EMAIL
        msg['To'] = email
        msg['Subject'] = 'Happy Birthday 🎉'
        msg.attach(MIMEText(email_html, 'html'))

        server.send_message(msg)

    server.quit()
    return jsonify({'status': 'sent'})
if __name__ == '__main__':
    app.run(debug=True)
