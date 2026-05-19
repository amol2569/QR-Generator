from flask import Flask, render_template, request, redirect, session, send_file, url_for, flash
import mysql.connector
import qrcode
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# connection

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="flaskuser",
        password="FlaskPass123",
        database="upi_qr_db"
    )


# ---------- Routes ----------

@app.route('/')
def index():
    return redirect('/login')

# ---------- Signup ----------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", (name, email, password))
            conn.commit()
            flash(f"Account created successfully! Please log in.", "success")
            return redirect('/login')
        except mysql.connector.IntegrityError:
            flash(f"Email already registered!", "danger")
        finally:
            cur.close()
            conn.close()
    return render_template('signup.html')

# ---------- Login ----------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user:
            session['loggedin'] = True
            session['name'] = user['name']
            session['email'] = user['email']
            return redirect('/home')
        else:
            flash(f"Invalid credentials!", "danger")
    return render_template('login.html')

# ---------- Home / QR Generator ----------
@app.route('/home', methods=['GET', 'POST'])
def home():
    if 'loggedin' not in session:
        return redirect('/login')

    qr_path = None
    if request.method == 'POST':
        upi = request.form['upi']
        amount = request.form['amount']
        note = request.form['note']

        upi_link = f"upi://pay?pa={upi}&am={amount}&tn={note}"
        img = qrcode.make(upi_link)

        if not os.path.exists('static/qrcodes'):
            os.makedirs('static/qrcodes')

        qqr_filename = f"qr_{session['name']}.png"
        path = os.path.join('static/qrcodes', qqr_filename)
        img.save(path)
        qr_path = qqr_filename   # pass just the filename


    return render_template('home.html', name=session['name'], qr_path=qr_path)

# ---------- Download QR ----------
@app.route('/download/<filename>')
def download(filename):
    return send_file(f"static/qrcodes/{filename}", as_attachment=True)

# ---------- Logout ----------
@app.route('/logout')
def logout():
    session.clear()
    flash(f"Logged out successfully!", "info")
    return redirect('/login')

import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="YourRootPassword",
        database="upi_qr_db"
    )
    print("Connection successful!")
    conn.close()
except mysql.connector.Error as err:
    print("Error:", err)



if __name__ == '__main__':
    app.run(debug=True)
