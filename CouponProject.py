from flask import Flask, render_template, request, redirect, url_for, flash, session
import random
import string
import sqlite3
import smtplib
from email.mime.text import MIMEText

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  

ADMIN_USERNAME = 'globalpetfoods_admin'
ADMIN_PASSWORD = 'Beaglesare#1'

DATABASE = 'coupons.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS coupons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            code TEXT NOT NULL UNIQUE,
            used BOOLEAN DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

def generate_unique_code(length=6):
    letters_and_digits = string.ascii_uppercase + string.digits
    return ''.join(random.choice(letters_and_digits) for i in range(length))

def send_email(to_email, code):
    smtp_server = 'smtp.gmail.com'
    smtp_port = 587
    smtp_user = 'kirchbergerneil22@gmail.com'       # Your Gmail address
    smtp_password = 'yfil aadb qcgb vmas'      # Use App Password, not your regular Gmail password

    subject = 'Your Unique Coupon Code'
    body = f'Here is your coupon code: {code}'

    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = smtp_user
    msg['To'] = to_email

    server = smtplib.SMTP(smtp_server, smtp_port)
    server.starttls()
    server.login(smtp_user, smtp_password)
    server.send_message(msg)
    server.quit()

@app.route('/', methods=['GET', 'POST'])

def request_code():
    if request.method == 'POST':
        email = request.form['email']
        code = generate_unique_code()
        
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO coupons (email, code) VALUES (?, ?)', (email, code))
            conn.commit()
        except sqlite3.IntegrityError:
            flash('This email already has a code. Please check your email or use another one.')
            return redirect(url_for('request_code'))
        finally:
            conn.close()

        send_email(email, code)
        flash('Code sent! Please check your email.')
        return redirect(url_for('request_code'))
    return render_template('request_code.html')

@app.route('/admin', methods=['GET', 'POST'])

def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid credentials')
            return redirect(url_for('admin_login'))
    return render_template('admin_login.html')

@app.route('/dashboard', methods=['GET', 'POST'])
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    if request.method == 'POST':
        code = request.form['code'].strip()

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT used FROM coupons WHERE code = ?', (code,))
        result = cur.fetchone()

        if result is None:
            flash('Invalid code.')
        elif result['used'] == 1:
            flash('This code has already been used.')
        else:
            cur.execute('UPDATE coupons SET used = 1 WHERE code = ?', (code,))
            conn.commit()
            flash('This code is valid and has now been marked as used.')

        conn.close()

    return render_template('admin_dashboard.html')
if __name__ == '__main__':
    init_db()
    app.run()