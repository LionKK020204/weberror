# app.py
from flask import Flask, request, g, render_template_string, redirect, url_for, session
import sqlite3

DB = 'students.db'
app = Flask(__name__)
app.secret_key = 'dev-secret'  # demo only

# NOTE: This app is intentionally vulnerable for testing purposes.
# - SQL injection: search uses string concatenation
# - XSS: reflected echo prints raw user input into HTML

def get_db():
    db = getattr(g, '_db', None)
    if db is None:
        db = g._db = sqlite3.connect(DB)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_db(exc):
    db = getattr(g, '_db', None)
    if db is not None:
        db.close()

@app.route('/')
def home():
    return redirect(url_for('search'))

# Reflected XSS endpoint
@app.route('/echo')
def echo():
    # vulnerable: raw user input will be injected into response (reflected XSS)
    q = request.args.get('q', '')
    # intentionally not escaping q
    html = f"""
    <!doctype html><html><body>
      <h2>Reflected XSS demo</h2>
      <form method="get">
        <input name="q" value="{q}">
        <button>Echo</button>
      </form>
      <div id="output">Reflected output: {q}</div>
      <p><a href="/search">Go to search (SQLi demo)</a></p>
    </body></html>
    """
    return html

# SQL injection endpoint (vulnerable)
@app.route('/search', methods=['GET', 'POST'])
def search():
    db = get_db()
    rows = []
    query_text = ''
    if request.method == 'POST':
        name = request.form.get('name', '')
        # ---------- VULNERABLE SQL (string concatenation) ----------
        # This concatenates user input into the SQL statement directly.
        # Scanners and static analysis will flag this.
        q = "SELECT id, ma_sv, ten_sv, dia_chi FROM students WHERE ten_sv LIKE '%" + name + "%'"
        query_text = q
        try:
            rows = db.execute(q).fetchall()
        except Exception as e:
            rows = []
            query_text += "  -- ERROR: " + str(e)
    return render_template_string('''
    <!doctype html><html><body>
      <h2>SQL Injection demo (POST search)</h2>
      <form method="post">
        Name: <input name="name">
        <button>Search</button>
      </form>
      <pre style="background:#eee;padding:8px">Executed SQL: {{ query_text }}</pre>
      {% if rows %}
        <table border="1" cellpadding="4">
          <tr><th>ID</th><th>Ma</th><th>Ten</th><th>Dia chi</th></tr>
          {% for r in rows %}
            <tr>
              <td>{{ r['id'] }}</td>
              <td>{{ r['ma_sv'] }}</td>
              <td>{{ r['ten_sv'] }}</td>
              <td>{{ r['dia_chi'] }}</td>
            </tr>
          {% endfor %}
        </table>
      {% endif %}
      <p><a href="/echo">Reflected XSS demo</a></p>
    </body></html>
    ''', rows=rows, query_text=query_text)

# simple login (safe-ish, demonstration only)
@app.route('/login', methods=['GET','POST'])
def login():
    msg = ''
    if request.method == 'POST':
        u = request.form.get('username')
        p = request.form.get('password')
        db = get_db()
        # parameterized here just as example (not required)
        row = db.execute("SELECT * FROM admin_user WHERE username=? AND password=?", (u,p)).fetchone()
        if row:
            session['admin'] = u
            return redirect(url_for('search'))
        msg = 'Invalid'
    return render_template_string('''
      <h2>Login (demo)</h2>
      <form method="post">
        Username <input name="username"><br>
        Password <input name="password"><br>
        <button>Login</button>
      </form>
      <div>{{msg}}</div>
    ''', msg=msg)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
