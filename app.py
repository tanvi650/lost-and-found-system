
import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, session
import psycopg2

# Load environment variables
load_dotenv()

# Initialize Flask
app = Flask(__name__)

# Secret key
app.secret_key = os.getenv("FLASK_SECRET_KEY")


# ---------- DB ----------

conn = psycopg2.connect(
    dbname="lostfound",
    user="postgres",
    password=os.getenv("Tanvirt23#"),
    host="localhost",
    port="5432"
)
)
cur = conn.cursor()

# ---------- LOGIN ----------
@app.route('/', methods=['GET', 'POST'])
def index():
    if 'username' in session:
        return redirect('/home')

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cur.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        user = cur.fetchone()

        if user:
            session['username'] = username
            return redirect('/home')

    return render_template('index.html')


# ---------- REGISTER ----------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cur.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
        conn.commit()

        session['username'] = username
        return redirect('/home')

    return render_template('register.html')


# ---------- HOME ----------
@app.route('/home')
def home():
    if 'username' not in session:
        return redirect('/')
    return render_template('home.html', username=session['username'])


# ---------- LOGOUT ----------
@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect('/')


# ---------- ADD ----------
@app.route('/add')
def add():
    if 'username' not in session:
        return redirect('/')
    return render_template('add.html')


# ---------- SUBMIT ----------
@app.route('/submit', methods=['POST'])
def submit():
    if 'username' not in session:
        return redirect('/')

    name = request.form['name']
    description = request.form['description']
    status = request.form['status']
    location = request.form['location']
    phone = request.form['phone']

    cur.execute(
        "INSERT INTO items (name, description, status, location, approval_status, phone, username) VALUES (%s,%s,%s,%s,%s,%s,%s)",
        (name, description, status, location, 'Pending', phone, session['username'])
    )
    conn.commit()

    return redirect('/admin')


# ---------- VIEW (NO FOUND ITEMS) ----------
@app.route('/view')
def view():
    if 'username' not in session:
        return redirect('/')

    cur.execute("""
        SELECT * FROM items
        WHERE approval_status='Approved'
        AND status != 'Found'
        ORDER BY id DESC
    """)
    items = cur.fetchall()

    return render_template('view.html', items=items)


# ---------- ADMIN ----------
@app.route('/admin')
def admin():
    if 'username' not in session:
        return redirect('/')

    cur.execute("SELECT * FROM items ORDER BY id DESC")
    items = cur.fetchall()

    return render_template('admin.html', items=items)


# ---------- APPROVE ----------
@app.route('/approve/<int:id>', methods=['POST'])
def approve(id):
    cur.execute("UPDATE items SET approval_status='Approved' WHERE id=%s", (id,))
    conn.commit()
    return redirect('/admin')


# ---------- REJECT ----------
@app.route('/reject/<int:id>', methods=['POST'])
def reject(id):
    cur.execute("UPDATE items SET approval_status='Rejected' WHERE id=%s", (id,))
    conn.commit()
    return redirect('/admin')


# ---------- MARK AS FOUND ----------
@app.route('/mark_found/<int:id>', methods=['POST'])
def mark_found(id):
    if 'username' not in session:
        return redirect('/')

    cur.execute(
        "UPDATE items SET status='Found' WHERE id=%s AND username=%s",
        (id, session['username'])
    )
    conn.commit()

    return redirect('/view')


# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)