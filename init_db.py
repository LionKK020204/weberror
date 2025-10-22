# init_db.py
import sqlite3

conn = sqlite3.connect('students.db')
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ma_sv TEXT UNIQUE,
    ten_sv TEXT,
    dia_chi TEXT
)
''')

c.execute('DELETE FROM students')
c.executemany(
    "INSERT INTO students (ma_sv, ten_sv, dia_chi) VALUES (?, ?, ?)",
    [
        ('SV001','Nguyen Van A','Hanoi'),
        ('SV002','Tran Thi B','HCMC'),
        ('SV003','Le Van C','Da Nang'),
    ]
)

# simple admin table (demo)
c.execute('''
CREATE TABLE IF NOT EXISTS admin_user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
''')
c.execute('DELETE FROM admin_user')
c.execute("INSERT INTO admin_user (username, password) VALUES (?, ?)", ('admin','admin123'))

conn.commit()
conn.close()
print("students.db created.")
