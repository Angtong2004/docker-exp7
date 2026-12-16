import os
import time
import psycopg2
from flask import Flask, request, redirect, url_for

app = Flask(__name__)

def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "db"),
        database=os.environ.get("DB_NAME", "studentdb"),
        user=os.environ.get("DB_USER", "postgres"),
        password=os.environ.get("DB_PASSWORD", "postgres"),
    )

def init_db():
    for _ in range(10):
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    department VARCHAR(50) NOT NULL
                );
            """)
            conn.commit()
            cur.close()
            conn.close()
            return
        except psycopg2.OperationalError:
            time.sleep(2)
    raise RuntimeError("Database not reachable after retries")

@app.route("/", methods=["GET"])
def index():
    return '''
    <h2>Student Management System</h2>
    <form method="POST" action="/add">
        Name: <input type="text" name="name" required><br><br>
        Department: <input type="text" name="department" required><br><br>
        <button type="submit">Add Student</button>
    </form>
    <br>
    <a href="/students">View Students</a>
    '''

@app.route("/add", methods=["POST"])
def add_student():
    name = request.form["name"]
    department = request.form["department"]
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO students (name, department) VALUES (%s, %s);", (name, department))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("view_students"))

@app.route("/students", methods=["GET"])
def view_students():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, department FROM students ORDER BY id;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    table_rows = "".join(f"<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td></tr>" for r in rows)
    return f'''
    <h2>Student Records</h2>
    <table border="1" cellpadding="6">
        <tr><th>ID</th><th>Name</th><th>Department</th></tr>
        {table_rows}
    </table>
    <br>
    <a href="/">Back to Home</a>
    '''

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
