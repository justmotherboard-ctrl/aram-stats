from flask import Flask, request, jsonify, send_from_directory, redirect, url_for, render_template, session
import sqlite3, os
from functools import wraps
import config

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = config.SECRET_KEY

DB = "aram.db"

def init_db():
    if not os.path.exists(DB):
        with sqlite3.connect(DB) as con:
            con.execute("""
                CREATE TABLE games (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    side TEXT NOT NULL,
                    result TEXT NOT NULL,
                    duration INTEGER NOT NULL,
                    date TEXT NOT NULL
                );
            """)
        print("✅ Datenbank erstellt")

def query_db(query, args=(), one=False):
    with sqlite3.connect(DB) as con:
        con.row_factory = sqlite3.Row
        cur = con.execute(query, args)
        rv = cur.fetchall()
        con.commit()
    return (rv[0] if rv else None) if one else rv

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get("user") != config.USERNAME:
            return redirect(url_for("login", next=request.path))
        return f(*args, **kwargs)
    return decorated

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username","")
        password = request.form.get("password","")
        if username == config.USERNAME and password == config.PASSWORD:
            session["user"] = username
            nxt = request.args.get("next") or url_for("serve_index")
            return redirect(nxt)
        else:
            return render_template("login.html", error="Ungültige Zugangsdaten")
    return render_template("login.html", error=None)

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

# --- Frontend ---
@app.route("/")
@login_required
def serve_index():
    return send_from_directory("static", "index.html")

# --- API (protected) ---
@app.route("/api/games", methods=["GET"])
@login_required
def get_games():
    games = query_db("SELECT * FROM games ORDER BY date DESC")
    return jsonify([dict(x) for x in games])

@app.route("/api/games", methods=["POST"])
@login_required
def add_game():
    data = request.json
    # basic validation
    side = data.get("side")
    result = data.get("result")
    duration = int(data.get("duration", 0))
    date = data.get("date")
    if not side or not result or duration <= 0 or not date:
        return jsonify({"status":"error","message":"Ungültige Daten"}), 400
    query_db("INSERT INTO games (side, result, duration, date) VALUES (?, ?, ?, ?)",
             (side, result, duration, date))
    return jsonify({"status": "ok"})

@app.route("/api/games/<int:game_id>", methods=["DELETE"])
@login_required
def delete_game(game_id):
    query_db("DELETE FROM games WHERE id = ?", (game_id,))
    return jsonify({"status": "deleted"})

@app.route("/api/stats", methods=["GET"])
@login_required
def stats():
    total = query_db("SELECT COUNT(*) AS c FROM games", one=True)["c"]
    wins = query_db("SELECT COUNT(*) AS c FROM games WHERE result='win'", one=True)["c"]
    avg_dur = query_db("SELECT AVG(duration) AS a FROM games", one=True)["a"]
    return jsonify({
        "total_games": total,
        "win_rate": round((wins / total) * 100, 2) if total else 0,
        "avg_duration": round(avg_dur, 1) if avg_dur else 0
    })

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
