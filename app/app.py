
import os
import socket
import time
from flask import Flask, render_template, request, redirect, url_for
from flask_mysqldb import MySQL

app = Flask(__name__)

app.config["MYSQL_HOST"] = os.environ.get("MYSQL_HOST", "db")
app.config["MYSQL_USER"] = os.environ.get("MYSQL_USER", "appuser")
app.config["MYSQL_PASSWORD"] = os.environ.get("MYSQL_PASSWORD", "two-tire")
app.config["MYSQL_DB"] = os.environ.get("MYSQL_DB", "devops_db")

mysql = MySQL(app)


def init_db(retries=10, delay=2):
    for attempt in range(1, retries + 1):
        try:
            with app.app_context():
                cur = mysql.connection.cursor()
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS messages (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        sender_name VARCHAR(100) NOT NULL DEFAULT 'Anonymous',
                        message TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                    """
                )
                mysql.connection.commit()
                cur.close()
            return
        except Exception as exc:
            if attempt == retries:
                raise RuntimeError(f"Database init failed after {retries} attempts: {exc}") from exc
            time.sleep(delay)


@app.route("/", methods=["GET"])
def index():
    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT sender_name, message, created_at FROM messages ORDER BY id DESC"
    )
    rows = cur.fetchall()
    cur.close()

    return render_template(
        "index.html",
        server_host=socket.gethostname(),
        messages=rows,
    )


@app.route("/submit", methods=["POST"])
def submit():
    sender_name = (request.form.get("sender_name") or "").strip() or "Anonymous"
    message = (request.form.get("message") or "").strip()

    if message:
        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO messages (sender_name, message) VALUES (%s, %s)",
            (sender_name, message),
        )
        mysql.connection.commit()
        cur.close()

    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)

