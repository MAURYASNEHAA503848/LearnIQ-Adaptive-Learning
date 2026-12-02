from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, os, random, json
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = "change-this-demo-secret-key"
DB = os.path.join(os.path.dirname(__file__), "learning.db")

SUBJECTS = ["Python", "Computer Networks", "Database Management"]

QUESTION_BANK = [
    # Python
    ("Python","Easy","Which symbol is used for comments in Python?","#","//","<!--","**",1,"A single-line Python comment starts with #."),
    ("Python","Easy","Which data type stores True or False?","int","bool","str","list",2,"The bool type stores True or False."),
    ("Python","Easy","Which keyword defines a function?","function","define","def","fun",3,"Use the def keyword to define a function."),
    ("Python","Medium","What is the output of len([2, 4, 6])?","2","3","4","6",2,"The list contains three elements."),
    ("Python","Medium","Which collection does not allow duplicate values?","list","tuple","set","dict",3,"A set stores unique values."),
    ("Python","Medium","What does range(3) generate?","1, 2, 3","0, 1, 2","0, 1, 2, 3","3 only",2,"range(3) generates 0, 1, and 2."),
    ("Python","Hard","Which statement is used to handle exceptions?","catch","error","try-except","final",3,"Python handles exceptions using try and except blocks."),
    ("Python","Hard","What is the result of [x*x for x in range(3)]?","[1, 4, 9]","[0, 1, 4]","[0, 1, 2]","[0, 2, 4]",2,"The squares of 0, 1, and 2 are 0, 1, and 4."),
    ("Python","Hard","Which method adds one item to the end of a list?","add()","append()","insertEnd()","push()",2,"append() adds an item at the end of a list."),
    # Networks
    ("Computer Networks","Easy","What does LAN stand for?","Large Area Network","Local Area Network","Long Access Node","Linked Area Network",2,"LAN means Local Area Network."),
    ("Computer Networks","Easy","Which device forwards packets between networks?","Hub","Repeater","Router","Keyboard",3,"A router forwards packets between networks."),
    ("Computer Networks","Easy","How many layers are in the OSI model?","4","5","6","7",4,"The OSI reference model has seven layers."),
    ("Computer Networks","Medium","Which protocol is connection-oriented?","UDP","TCP","IP","ARP",2,"TCP establishes a connection before reliable data transfer."),
    ("Computer Networks","Medium","Which layer is responsible for routing in OSI?","Physical","Data Link","Network","Session",3,"The Network layer handles logical addressing and routing."),
    ("Computer Networks","Medium","What is the default port for HTTPS?","21","25","80","443",4,"HTTPS commonly uses TCP port 443."),
    ("Computer Networks","Hard","Which protocol resolves an IP address to a MAC address on a local network?","DNS","ARP","FTP","SMTP",2,"ARP maps an IPv4 address to a MAC address on a local network."),
    ("Computer Networks","Hard","Which subnet mask corresponds to /24?","255.0.0.0","255.255.0.0","255.255.255.0","255.255.255.255",3,"A /24 prefix has 24 network bits."),
    ("Computer Networks","Hard","Which TCP flag initiates a connection?","FIN","RST","SYN","ACK",3,"The SYN flag is used to initiate a TCP connection."),
    # DBMS
    ("Database Management","Easy","What does SQL stand for?","Structured Query Language","Simple Question Language","Sequential Query List","System Query Link",1,"SQL means Structured Query Language."),
    ("Database Management","Easy","Which command retrieves data from a table?","GET","OPEN","SELECT","FETCH TABLE",3,"SELECT retrieves records from a database."),
    ("Database Management","Easy","A primary key must be:","Duplicate","Unique","Empty","Optional in every table",2,"A primary key uniquely identifies each row."),
    ("Database Management","Medium","Which clause filters grouped records?","WHERE","ORDER BY","HAVING","GROUP",3,"HAVING filters groups after aggregation."),
    ("Database Management","Medium","Which command removes all rows but keeps table structure?","DROP","TRUNCATE","DELETE DATABASE","REMOVE",2,"TRUNCATE removes all rows while retaining the table."),
    ("Database Management","Medium","Which normal form removes partial dependency?","1NF","2NF","3NF","BCNF only",2,"Second Normal Form removes partial dependencies."),
    ("Database Management","Hard","Which ACID property guarantees all-or-nothing transactions?","Consistency","Isolation","Durability","Atomicity",4,"Atomicity means a transaction fully happens or does not happen."),
    ("Database Management","Hard","A foreign key is used to:","Encrypt a table","Link related tables","Sort rows","Create a backup",2,"A foreign key establishes a relationship with another table's key."),
    ("Database Management","Hard","Which join returns only matching rows from both tables?","LEFT JOIN","RIGHT JOIN","INNER JOIN","FULL OUTER JOIN",3,"INNER JOIN returns rows with matching join values.")
]

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()
    con.executescript("""
    CREATE TABLE IF NOT EXISTS users(
      id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
      email TEXT UNIQUE NOT NULL, password TEXT NOT NULL, role TEXT DEFAULT 'student');
    CREATE TABLE IF NOT EXISTS questions(
      id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT, difficulty TEXT,
      question TEXT, a TEXT, b TEXT, c TEXT, d TEXT, answer INTEGER, explanation TEXT);
    CREATE TABLE IF NOT EXISTS results(
      id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, subject TEXT,
      score INTEGER, total INTEGER, percentage REAL, level TEXT, weak_topic TEXT,
      created_at TEXT);
    """)
    count = con.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    if count == 0:
        con.executemany("""INSERT INTO questions
        (subject,difficulty,question,a,b,c,d,answer,explanation)
        VALUES(?,?,?,?,?,?,?,?,?)""", QUESTION_BANK)
    admin = con.execute("SELECT id FROM users WHERE email='admin@demo.com'").fetchone()
    if not admin:
        con.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                    ("Demo Admin","admin@demo.com",generate_password_hash("admin123"),"admin"))
    con.commit()
    con.close()

init_db()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def current_user():
    if "user_id" not in session:
        return None
    con = db()
    user = con.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
    con.close()
    return user

@app.context_processor
def inject_user():
    return {"logged_user": current_user()}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name","").strip()
        email = request.form.get("email","").strip().lower()
        password = request.form.get("password","")
        if not name or not email or len(password) < 6:
            flash("Enter all details. Password must contain at least 6 characters.", "danger")
            return render_template("register.html")
        con = db()
        try:
            con.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                        (name,email,generate_password_hash(password)))
            con.commit()
            flash("Account created! Please login.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("This email is already registered.", "danger")
        finally:
            con.close()
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email","").strip().lower()
        password = request.form.get("password","")
        con = db()
        user = con.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        con.close()
        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            flash("Welcome back, " + user["name"] + "!", "success")
            return redirect(url_for("admin") if user["role"] == "admin" else url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    con = db()
    results = con.execute("SELECT * FROM results WHERE user_id=? ORDER BY id DESC LIMIT 5",
                          (session["user_id"],)).fetchall()
    total = con.execute("SELECT COUNT(*) FROM results WHERE user_id=?", (session["user_id"],)).fetchone()[0]
    avg = con.execute("SELECT AVG(percentage) FROM results WHERE user_id=?", (session["user_id"],)).fetchone()[0]
    con.close()
    return render_template("dashboard.html", results=results, total=total, avg=round(avg or 0,1))

@app.route("/subjects")
@login_required
def subjects():
    return render_template("subjects.html", subjects=SUBJECTS)

@app.route("/start-test/<subject>")
@login_required
def start_test(subject):
    if subject not in SUBJECTS:
        flash("Invalid subject.", "danger")
        return redirect(url_for("subjects"))
    con = db()
    q = con.execute("SELECT * FROM questions WHERE subject=? AND difficulty='Easy' ORDER BY RANDOM() LIMIT 1",
                    (subject,)).fetchone()
    con.close()
    if not q:
        flash("No questions available for this subject.", "danger")
        return redirect(url_for("subjects"))
    session["quiz"] = {"subject":subject,"question_ids":[q["id"]],"answers":[],"difficulty":"Easy","correct":0,"step":0}
    return redirect(url_for("quiz"))

@app.route("/quiz", methods=["GET","POST"])
@login_required
def quiz():
    quizdata = session.get("quiz")
    if not quizdata:
        return redirect(url_for("subjects"))
    con = db()
    if request.method == "POST":
        qid = int(request.form.get("question_id",0))
        selected = int(request.form.get("answer",0))
        q = con.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
        if not q:
            con.close()
            flash("Question not found.", "danger")
            return redirect(url_for("subjects"))
        correct = selected == q["answer"]
        quizdata["answers"].append({"question_id":qid,"selected":selected,"correct":correct})
        if correct:
            quizdata["correct"] += 1
            quizdata["difficulty"] = "Hard" if quizdata["difficulty"] == "Medium" else ("Medium" if quizdata["difficulty"] == "Easy" else "Hard")
        else:
            quizdata["difficulty"] = "Easy" if quizdata["difficulty"] == "Medium" else ("Medium" if quizdata["difficulty"] == "Hard" else "Easy")
        quizdata["step"] += 1
        if quizdata["step"] >= 8:
            session["quiz"] = quizdata
            con.close()
            return redirect(url_for("finish_quiz"))
        used = quizdata["question_ids"]
        nextq = con.execute("""SELECT * FROM questions WHERE subject=? AND difficulty=?
                             AND id NOT IN (%s) ORDER BY RANDOM() LIMIT 1""" %
                            ",".join("?"*len(used)),
                            [quizdata["subject"],quizdata["difficulty"]]+used).fetchone()
        if not nextq:
            nextq = con.execute("""SELECT * FROM questions WHERE subject=? AND id NOT IN (%s)
                                 ORDER BY RANDOM() LIMIT 1""" % ",".join("?"*len(used)),
                                [quizdata["subject"]]+used).fetchone()
        if not nextq:
            con.close()
            return redirect(url_for("finish_quiz"))
        quizdata["question_ids"].append(nextq["id"])
        session["quiz"] = quizdata
        con.close()
        return redirect(url_for("quiz"))
    qid = quizdata["question_ids"][-1]
    q = con.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    con.close()
    return render_template("quiz.html", q=q, step=quizdata["step"]+1, total=8,
                           difficulty=quizdata["difficulty"], subject=quizdata["subject"])

@app.route("/finish")
@login_required
def finish_quiz():
    quizdata = session.pop("quiz",None)
    if not quizdata:
        return redirect(url_for("dashboard"))
    total = len(quizdata["answers"])
    score = quizdata["correct"]
    percentage = round(score/total*100,1) if total else 0
    # Fuzzy-style inference: weighted membership across score bands.
    if percentage >= 80: level, advice = "Advanced", "Great work! Try advanced practice and explain concepts to others."
    elif percentage >= 55: level, advice = "Intermediate", "Good progress. Revise medium-level concepts and attempt another test."
    else: level, advice = "Beginner", "Start with fundamentals, review explanations, and practice easy questions."
    topic_correct = {}
    con = db()
    for ans in quizdata["answers"]:
        row = con.execute("SELECT difficulty FROM questions WHERE id=?",(ans["question_id"],)).fetchone()
        topic_correct[row["difficulty"]] = topic_correct.get(row["difficulty"],0) + (1 if ans["correct"] else 0)
    weak = min(topic_correct, key=topic_correct.get) if topic_correct else "Fundamentals"
    con.execute("""INSERT INTO results(user_id,subject,score,total,percentage,level,weak_topic,created_at)
                   VALUES(?,?,?,?,?,?,?,?)""",
                (session["user_id"],quizdata["subject"],score,total,percentage,level,weak,datetime.now().strftime("%d %b %Y, %I:%M %p")))
    con.commit()
    con.close()
    return render_template("result.html", subject=quizdata["subject"], score=score,total=total,
                           percentage=percentage,level=level,weak=weak,advice=advice)

@app.route("/history")
@login_required
def history():
    con = db()
    rows = con.execute("SELECT * FROM results WHERE user_id=? ORDER BY id DESC",(session["user_id"],)).fetchall()
    con.close()
    return render_template("history.html", rows=rows)

@app.route("/study-plan")
@login_required
def study_plan():
    con = db()
    recent = con.execute("SELECT * FROM results WHERE user_id=? ORDER BY id DESC LIMIT 1",
                         (session["user_id"],)).fetchone()
    con.close()
    plan = []
    if recent:
        weak = recent["weak_topic"]
        plan = [
            ("Day 1","Revise fundamentals and read notes for 30 minutes."),
            ("Day 2","Practice 10 easy questions and review every explanation."),
            ("Day 3","Study the weak area: " + weak + " difficulty concepts."),
            ("Day 4","Attempt 10 medium questions."),
            ("Day 5","Take a timed mini-test and review mistakes.")
        ]
    else:
        plan = [("Day 1","Choose a subject and take your first adaptive test."),
                ("Day 2","Review the explanations for every question."),
                ("Day 3","Practice fundamentals for 30 minutes."),
                ("Day 4","Attempt a second test and compare your score."),
                ("Day 5","Focus on the topic where you made the most mistakes.")]
    return render_template("study_plan.html", plan=plan, recent=recent)

@app.route("/admin")
@login_required
def admin():
    if session.get("role") != "admin":
        flash("Admin access only.", "danger")
        return redirect(url_for("dashboard"))
    con = db()
    users = con.execute("SELECT id,name,email,role FROM users ORDER BY id DESC").fetchall()
    questions = con.execute("SELECT * FROM questions ORDER BY subject,difficulty,id").fetchall()
    results = con.execute("""SELECT results.*, users.name FROM results JOIN users ON users.id=results.user_id
                             ORDER BY results.id DESC LIMIT 20""").fetchall()
    con.close()
    return render_template("admin.html", users=users, questions=questions, results=results)

@app.route("/admin/add-question", methods=["POST"])
@login_required
def add_question():
    if session.get("role") != "admin":
        return redirect(url_for("dashboard"))
    vals = [request.form.get(k,"").strip() for k in ["subject","difficulty","question","a","b","c","d","explanation"]]
    answer = int(request.form.get("answer",1))
    if vals[0] not in SUBJECTS or vals[1] not in ["Easy","Medium","Hard"] or not all(vals[2:]):
        flash("Please complete all question fields.", "danger")
        return redirect(url_for("admin"))
    con = db()
    con.execute("""INSERT INTO questions(subject,difficulty,question,a,b,c,d,answer,explanation)
                   VALUES(?,?,?,?,?,?,?,?,?)""", (vals[0],vals[1],vals[2],vals[3],vals[4],vals[5],vals[6],answer,vals[7]))
    con.commit()
    con.close()
    flash("Question added successfully.", "success")
    return redirect(url_for("admin"))

@app.route("/admin/delete-question/<int:qid>", methods=["POST"])
@login_required
def delete_question(qid):
    if session.get("role") != "admin":
        return redirect(url_for("dashboard"))
    con = db()
    con.execute("DELETE FROM questions WHERE id=?",(qid,))
    con.commit()
    con.close()
    flash("Question deleted.", "success")
    return redirect(url_for("admin"))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
