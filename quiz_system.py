from flask import Flask, request, session, redirect
import sqlite3
import hashlib

app = Flask(__name__)
app.secret_key = "abc123xyz789"

DB = "quiz_app.db"   # new db file name - avoids old db conflict

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def make_hash(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def setup():
    conn = get_db()
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        is_admin INTEGER DEFAULT 0
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_id INTEGER,
        question TEXT NOT NULL,
        option_a TEXT NOT NULL,
        option_b TEXT NOT NULL,
        option_c TEXT NOT NULL,
        option_d TEXT NOT NULL,
        correct_answer TEXT NOT NULL
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        category_id INTEGER,
        score INTEGER,
        total INTEGER,
        wrong INTEGER,
        skipped INTEGER,
        date TEXT DEFAULT CURRENT_TIMESTAMP
    )""")

    # admin credentials: 
    admin_pw = make_hash("shivi123")
    c.execute("INSERT OR IGNORE INTO users (username,email,password,is_admin) VALUES (?,?,?,?)",
              ("shivi", "shivi@quiz.com", admin_pw, 1))

    c.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", ("Python",))
    c.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", ("General Knowledge",))
    c.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", ("Mathematics",))
    c.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", ("Science",))
    c.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", ("Computer Basics",))
    c.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", ("English Grammar",))
    c.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", ("History",))
    c.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", ("Geography",))
    conn.commit()

    c.execute("SELECT COUNT(*) FROM questions")
    if c.fetchone()[0] == 0:
        qs = [
            # Python (cat 1)
            (1,"What is the output of print(2+3)?","4","5","6","23","B"),
            (1,"Which keyword defines a function in Python?","fun","def","function","define","B"),
            (1,"How do you create a list in Python?","list={}","list=()","list=[]","list=<>","C"),
            (1,"What does len() function return?","Adds items","Length of object","Deletes item","Sorts list","B"),
            (1,"Which of these is a string?","123","12.5","True","'hello'","D"),
            (1,"How do you write a comment in Python?","//","/* */","#","<!--","C"),
            (1,"What is the result of 10 % 3?","3","1","0","2","B"),
            (1,"Which function displays output?","input()","show()","print()","display()","C"),
            (1,"How do you take input from user?","input()","get()","read()","scan()","A"),
            (1,"What data type is True or False?","int","string","boolean","float","C"),
            # General Knowledge (cat 2)
            (2,"What is the capital of India?","Mumbai","Delhi","Kolkata","Chennai","B"),
            (2,"How many days are in a week?","5","6","7","8","C"),
            (2,"Which is the largest planet?","Earth","Saturn","Mars","Jupiter","D"),
            (2,"At what temperature does water boil?","90 C","95 C","100 C","110 C","C"),
            (2,"How many colors are in a rainbow?","5","6","7","8","C"),
            (2,"Who invented the telephone?","Edison","Newton","Graham Bell","Tesla","C"),
            (2,"Which gas do plants absorb from air?","Oxygen","Nitrogen","Carbon Dioxide","Hydrogen","C"),
            (2,"How many months are there in a year?","10","11","12","13","C"),
            (2,"Which is the largest ocean on Earth?","Atlantic","Indian","Arctic","Pacific","D"),
            (2,"Which is the fastest land animal?","Lion","Cheetah","Horse","Tiger","B"),
            # Mathematics (cat 3)
            (3,"What is 5 multiplied by 5?","20","25","30","35","B"),
            (3,"What is the square root of 81?","7","8","9","10","C"),
            (3,"What is 15 percent of 200?","20","25","30","35","C"),
            (3,"If x + 5 = 10 then x equals?","3","4","5","6","C"),
            (3,"What is 2 to the power of 3?","6","8","9","12","B"),
            (3,"What is 100 divided by 4?","20","25","30","40","B"),
            (3,"Approximate value of pi?","2.14","3.14","4.14","1.14","B"),
            (3,"How many sides does a triangle have?","2","3","4","5","B"),
            (3,"What is 12 multiplied by 12?","124","134","144","154","C"),
            (3,"What is 50 percent of 80?","30","35","40","45","C"),
            # Science (cat 4)
            (4,"What is the chemical formula of water?","H2O2","HO","H2O","H3O","C"),
            (4,"Which planet is closest to the Sun?","Venus","Earth","Mars","Mercury","D"),
            (4,"What is the powerhouse of the cell?","Nucleus","Ribosome","Mitochondria","Membrane","C"),
            (4,"How many bones are in the human body?","186","196","206","216","C"),
            (4,"What gas do humans breathe in?","CO2","Oxygen","Nitrogen","Hydrogen","B"),
            (4,"Which is the largest organ in the human body?","Heart","Liver","Lung","Skin","D"),
            (4,"Speed of light is approximately?","3 lakh km/s","1 lakh km/s","5 lakh km/s","2 lakh km/s","A"),
            (4,"What is the boiling point of water in Fahrenheit?","100F","180F","212F","220F","C"),
            (4,"DNA stands for?","Deoxyribose Nucleic Acid","Di Nucleic Acid","Deoxyribonucleic Acid","Double Nucleic Acid","C"),
            (4,"Which vitamin is produced by sunlight?","Vitamin A","Vitamin B","Vitamin C","Vitamin D","D"),
            # Computer Basics (cat 5)
            (5,"What does CPU stand for?","Central Process Unit","Central Processing Unit","Core Processing Unit","Computer Process Unit","B"),
            (5,"What does RAM stand for?","Read Access Memory","Random Access Memory","Read And Memory","Run Access Memory","B"),
            (5,"Which is an input device?","Monitor","Printer","Keyboard","Speaker","C"),
            (5,"What does WWW stand for?","World Wide Web","World Web Wide","Wide World Web","Web World Wide","A"),
            (5,"Which of these is an Operating System?","MS Word","Windows","Google Chrome","Photoshop","B"),
            (5,"What does USB stand for?","Universal Serial Bus","United Serial Bus","Universal System Bus","Unique Serial Bus","A"),
            (5,"Which key is used to delete text to the right of cursor?","Backspace","Delete","Ctrl","Shift","B"),
            (5,"What is 1 Byte equal to?","4 bits","8 bits","16 bits","32 bits","B"),
            (5,"Which is NOT a web browser?","Chrome","Firefox","Windows","Safari","C"),
            (5,"What does PDF stand for?","Portable Document Format","Print Document File","Portable Data File","Printed Document Format","A"),
            # English Grammar (cat 6)
            (6,"Which is a noun in this sentence: The dog runs fast?","runs","fast","The","dog","D"),
            (6,"What is the plural of 'child'?","childs","childes","children","child's","C"),
            (6,"Choose the correct sentence:","He go to school","He goes to school","He going to school","He gone to school","B"),
            (6,"What is the opposite of 'ancient'?","Old","Modern","Weak","Small","B"),
            (6,"Which is an adjective?","Run","Quickly","Beautiful","Jump","C"),
            (6,"What is the past tense of 'go'?","goed","goes","gone","went","D"),
            (6,"Which punctuation ends a question?","Full stop","Comma","Question mark","Exclamation mark","C"),
            (6,"Choose the correct spelling:","Recieve","Receive","Receve","Receeve","B"),
            (6,"Which word is a synonym of 'happy'?","Sad","Angry","Joyful","Tired","C"),
            (6,"What is the feminine of 'king'?","Princess","Lady","Queen","Duchess","C"),
            # History (cat 7)
            (7,"Who was the first President of India?","Nehru","Gandhi","Rajendra Prasad","Ambedkar","C"),
            (7,"In which year did India get independence?","1945","1946","1947","1948","C"),
            (7,"Who built the Taj Mahal?","Akbar","Humayun","Shah Jahan","Aurangzeb","C"),
            (7,"Which country was the first to land on the Moon?","Russia","China","USA","India","C"),
            (7,"Who was known as the Father of the Nation in India?","Nehru","Bhagat Singh","Subhash Chandra Bose","Mahatma Gandhi","D"),
            (7,"The First World War started in which year?","1910","1912","1914","1916","C"),
            (7,"Who invented the electric bulb?","Bell","Tesla","Edison","Newton","C"),
            (7,"Which empire was the largest in history?","Roman","British","Mongol","Ottoman","C"),
            (7,"Who wrote the Indian National Anthem?","Bankim Chandra","Rabindranath Tagore","Subhash Bose","Gandhi","B"),
            (7,"The Battle of Panipat first took place in which year?","1526","1556","1576","1606","A"),
            # Geography (cat 8)
            (8,"What is the longest river in the world?","Amazon","Ganga","Nile","Yangtze","C"),
            (8,"Which is the smallest country in the world?","Monaco","Maldives","Vatican City","San Marino","C"),
            (8,"Mount Everest is located in which country?","India","China","Tibet","Nepal","D"),
            (8,"Which is the largest country by area?","China","USA","Canada","Russia","D"),
            (8,"What is the capital of Japan?","Beijing","Seoul","Bangkok","Tokyo","D"),
            (8,"Which is the largest desert in the world?","Sahara","Arabian","Gobi","Antarctic","D"),
            (8,"Which continent has the most countries?","Asia","Europe","Africa","Americas","C"),
            (8,"What is the capital of Australia?","Sydney","Melbourne","Canberra","Brisbane","C"),
            (8,"Which ocean is the smallest?","Atlantic","Indian","Pacific","Arctic","D"),
            (8,"The Equator passes through which continent?","Europe","Asia","Africa","Australia","C"),
        ]
        for q in qs:
            c.execute("INSERT INTO questions (category_id,question,option_a,option_b,option_c,option_d,correct_answer) VALUES (?,?,?,?,?,?,?)", q)
        conn.commit()
    conn.close()

# ── CSS ─────────────────────────────────────────────────────────────────────
CSS = """
<style>
* {
 margin:0;
 padding:0;
  box-sizing:border-box; 
  }
body {
 font-family:Arial,sans-serif;
  background:#f0f2f5;
   }
.navbar {
 background:#1a3a5c;
  color:white;
   padding:13px 24px;
    display:flex; 
    justify-content:space-between;
     align-items:center; 
     }
.navbar h2 { font-size:20px; }
.navbar a {
 color:white;
  text-decoration:none; 
  padding:6px 14px; 
  border-radius:4px; 
  font-size:14px;
   margin-left:6px;
    }
.nav-home { background:#2980b9; }
.nav-history { background:#27ae60; }
.nav-admin { background:#8e44ad; }
.nav-logout { background:#e74c3c; }
.center-wrap {
 display:flex; 
 justify-content:center; 
 align-items:center; 
 min-height:90vh;
  }
.auth-card {
 background:white; 
 padding:32px; 
 border-radius:8px; 
 width:370px; 
 box-shadow:0 2px 10px rgba(0,0,0,0.12);
  }
.auth-card h2 {
 text-align:center;
  margin-bottom:22px;
   color:#1a3a5c;
    font-size:24px; 
    }
.field { margin-bottom:15px; }
.field label {
 display:block; 
 font-size:13px;
  color:#555; 
  margin-bottom:5px;
   }
.field input {
 width:100%; 
 padding:10px 13px;
  border:1px solid #ccc;
   border-radius:5px;
    font-size:14px;
     }
.field input:focus { outline:none; border-color:#2980b9; }
.submit-btn {
 width:100%; 
 padding:11px; 
 background:#1a3a5c;
  color:white; 
  border:none; 
  border-radius:5px;
   font-size:15px; 
   cursor:pointer; 
   margin-top:4px; 
   }
.submit-btn:hover { background:#2c5282; }
.link-row { 
text-align:center;
 margin-top:14px; 
 font-size:13px; 
 color:#555; 
 }
.link-row a { color:#2980b9; }
.hint-text {
 text-align:center;
  margin-top:8px;
   font-size:12px; 
   color:#aaa; 
   }
.err {
 background:#fdecea;
  color:#c0392b; 
  border:1px solid #f5c6cb;
   padding:9px 13px; 
   border-radius:5px; 
   font-size:13px;
    margin-bottom:14px;
     }
.ok {
 background:#d4edda; 
 color:#155724; 
 border:1px solid #c3e6cb; 
 padding:9px 13px; 
 border-radius:5px; 
 font-size:13px; 
 margin-bottom:14px; 
 }
.page-wrap {
 max-width:960px; 
 margin:28px auto;
  padding:0 20px; 
  }
.page-title { font-size:20px; color:#1a3a5c; margin-bottom:18px; }
.cat-row { display:flex; flex-wrap:wrap; gap:18px; }
.cat-box { 
background:white;
 border:1px solid #ddd;
  border-radius:8px; 
  padding:22px 20px; 
  width:190px; 
  text-align:center; 
  box-shadow:0 1px 4px rgba(0,0,0,0.08);
   }
.cat-box h4 {
 color:#1a3a5c; 
 margin-bottom:8px; 
 font-size:16px;
  }
.cat-box p { 
font-size:12px; 
color:#999; 
margin-bottom:14px; 
}
.cat-box a { 
background:#2980b9;
 color:white; 
 padding:7px 18px; 
 border-radius:4px; 
 text-decoration:none; 
 font-size:14px;
  }
.quiz-top { 
display:flex; 
justify-content:space-between;
 align-items:center; 
 margin-bottom:14px; 
 background:white; 
 padding:12px 18px;
  border-radius:8px; 
  box-shadow:0 1px 4px rgba(0,0,0,0.08);
   }
.quiz-info { font-size:14px; color:#555; }
.timer { font-size:22px; font-weight:bold; color:#e74c3c; }
.q-dots { display:flex; flex-wrap:wrap; gap:7px; margin-bottom:14px; }
.q-dots span {
 width:33px; 
 height:33px; 
 border:1px solid #ccc; 
 border-radius:4px; 
 display:flex; 
 align-items:center; 
 justify-content:center;
  font-size:12px; 
  background:white;
   }
.q-card {
 background:white;
  padding:22px;
   border-radius:8px; 
   box-shadow:0 1px 4px rgba(0,0,0,0.08);
    margin-bottom:14px; 
    }
.q-card h4 { font-size:16px; color:#1a3a5c; margin-bottom:16px; line-height:1.5; }
.opt {
 display:flex; 
 align-items:center; 
 gap:10px; 
 padding:10px 14px;
  border:1px solid #ddd;
   border-radius:5px;
    margin-bottom:9px; 
    background:#fafafa;
     cursor:pointer; 
     font-size:14px; 
     }
.opt:hover { background:#eaf4fb; border-color:#2980b9; }
.opt input[type=radio] { width:16px; height:16px; }
.btn-row { display:flex; gap:10px; flex-wrap:wrap; }
.btn { 
padding:9px 22px;
 border:none;
  border-radius:5px; 
  cursor:pointer; 
  font-size:14px; 
  color:white; 
  }
.btn-blue { background:#2980b9; }
.btn-green { background:#27ae60; }
.result-card { 
background:white; 
padding:26px; 
border-radius:8px; 
box-shadow:0 1px 4px rgba(0,0,0,0.08); 
text-align:center; 
margin-bottom:20px; 
}
.result-card h2 { color:#1a3a5c; margin-bottom:10px; }
.big-num { font-size:54px; font-weight:bold; color:#2980b9; margin:8px 0; }
.three-stats { display:flex; justify-content:center; gap:36px; margin:16px 0; }
.s-box .val { font-size:28px; font-weight:bold; }
.s-box .lbl { font-size:12px; color:#999; }
.grade-tag {
 display:inline-block; 
 padding:5px 20px; 
 border-radius:20px; 
 font-weight:bold; 
 font-size:17px; 
 margin:6px 0 10px; 
 }
.chart-card {
 background:white;
  padding:20px; 
  border-radius:8px; 
  box-shadow:0 1px 4px rgba(0,0,0,0.08); 
  margin-bottom:20px;
   }
.chart-card h4 { color:#1a3a5c; margin-bottom:14px; }
.review-box {
 background:white;
  border-radius:8px; 
  box-shadow:0 1px 4px rgba(0,0,0,0.08); 
  overflow:hidden; 
  margin-bottom:20px; 
  }
.review-box h4 { 
padding:13px 18px; 
background:#f5f7fa;
 border-bottom:1px solid #eee; 
 color:#1a3a5c;
  }
.r-item { padding:13px 18px; border-bottom:1px solid #f0f0f0; font-size:14px; }
.r-item:last-child { border-bottom:none; }
.r-q { font-weight:bold; margin-bottom:5px; color:#333; }
.r-correct { color:#27ae60; }
.r-wrong { color:#e74c3c; }
.r-skip { color:#f39c12; }
.link-btn { 
display:inline-block;
 padding:9px 22px;
  border-radius:5px; 
  text-decoration:none; 
  font-size:14px;
   color:white;
    }
.lb-blue { background:#2980b9; }
.lb-green { background:#27ae60; }
tbl { width:100%; }
table { 
width:100%;
 border-collapse:collapse;
  background:white; 
  border-radius:8px;
   overflow:hidden; 
   box-shadow:0 1px 4px rgba(0,0,0,0.08);
    margin-bottom:22px; 
    }
th { background:#1a3a5c; color:white; padding:11px 14px; text-align:left; font-size:13px; }
td { padding:10px 14px; border-bottom:1px solid #eee; font-size:13px; }
tr:last-child td { border-bottom:none; }
.del { 
background:#e74c3c; 
color:white; 
border:none; 
padding:5px 13px; 
border-radius:4px; 
cursor:pointer;
 font-size:12px; 
 text-decoration:none;
  display:inline-block; 
  }
.admin-form {
 background:white;
  padding:22px;
   border-radius:8px;
    box-shadow:0 1px 4px rgba(0,0,0,0.08);
     margin-bottom:22px;
      }
.admin-form h4 { color:#1a3a5c; margin-bottom:16px; }
.admin-form label { font-size:13px; color:#555; display:block; margin-bottom:4px; }
.admin-form input, .admin-form select {
 width:100%;
  padding:9px 12px; 
  border:1px solid #ccc;
   border-radius:4px;
    font-size:13px;
     margin-bottom:11px;
      }
.two-col { display:grid; grid-template-columns:1fr 1fr; gap:12px; }
.add-btn { background:#27ae60; color:white; border:none; padding:10px 24px; border-radius:5px; cursor:pointer; font-size:14px; }
.sec-title { font-size:17px; font-weight:bold; color:#1a3a5c; margin:24px 0 12px; }
</style>
"""

# ── NAVBAR ───────────────────────────────────────────────────────────────────
def make_nav():
    admin_link = ''
    if session.get("is_admin"):
        admin_link = '<a href="/admin" class="nav-admin">Admin</a>'
    return f"""
    <div class="navbar">
        <h2>Online Quiz System</h2>
        <div>
            <a href="/home" class="nav-home">Home</a>
            <a href="/history" class="nav-history">My Results</a>
            {admin_link}
            <a href="/logout" class="nav-logout">Logout</a>
        </div>
    </div>"""

# ── ROUTES ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    if "user_id" in session:
        return redirect("/home")
    return redirect("/login")

@app.route("/login", methods=["GET","POST"])
def login():
    err = ""
    if request.method == "POST":
        uname = request.form.get("username","").strip()
        pw    = request.form.get("password","").strip()
        if not uname or not pw:
            err = "Please enter username and password."
        else:
            conn = get_db()
            row = conn.execute(
                "SELECT * FROM users WHERE username=? AND password=?",
                (uname, make_hash(pw))
            ).fetchone()
            conn.close()
            if row:
                session.clear()
                session["user_id"]  = row["id"]
                session["username"] = row["username"]
                session["is_admin"] = bool(row["is_admin"])
                return redirect("/home")
            else:
                err = "Incorrect username or password. Please try again."

    err_html = f'<div class="err">{err}</div>' if err else ""
    return f"""<!DOCTYPE html><html><head><title>Login - Online Quiz System</title>{CSS}</head><body>
    <div class="center-wrap">
      <div class="auth-card">
        <h2>Login</h2>
        {err_html}
        <form method="POST" action="/login">
          <div class="field"><label>Username</label><input type="text" name="username" placeholder="Enter username" autocomplete="off"></div>
          <div class="field"><label>Password</label><input type="password" name="password" placeholder="Enter password"></div>
          <button type="submit" class="submit-btn">Login</button>
        </form>
        <div class="link-row">Don't have an account? <a href="/register">Register here</a></div>
        <div class="hint-text">Admin &rarr; username: <b>shivi</b> &nbsp; password: <b>shivi123</b></div>
      </div>
    </div></body></html>"""

@app.route("/register", methods=["GET","POST"])
def register():
    err = ""
    ok  = ""
    if request.method == "POST":
        uname = request.form.get("username","").strip()
        email = request.form.get("email","").strip()
        pw    = request.form.get("password","").strip()
        if not uname or not email or not pw:
            err = "All fields are required."
        elif len(pw) < 4:
            err = "Password must be at least 4 characters."
        else:
            try:
                conn = get_db()
                conn.execute(
                    "INSERT INTO users (username,email,password) VALUES (?,?,?)",
                    (uname, email, make_hash(pw))
                )
                conn.commit()
                conn.close()
                ok = "Registration successful! You can now login."
            except Exception:
                err = "Username or email already taken. Try a different one."

    err_html = f'<div class="err">{err}</div>' if err else ""
    ok_html  = f'<div class="ok">{ok}</div>'  if ok  else ""
    return f"""<!DOCTYPE html><html><head><title>Register - Online Quiz System</title>{CSS}</head><body>
    <div class="center-wrap">
      <div class="auth-card">
        <h2>Register</h2>
        {err_html}{ok_html}
        <form method="POST" action="/register">
          <div class="field"><label>Username</label><input type="text" name="username" placeholder="Choose a username" autocomplete="off"></div>
          <div class="field"><label>Email</label><input type="email" name="email" placeholder="Your email"></div>
          <div class="field"><label>Password</label><input type="password" name="password" placeholder="Choose a password"></div>
          <button type="submit" class="submit-btn">Register</button>
        </form>
        <div class="link-row">Already have an account? <a href="/login">Login here</a></div>
      </div>
    </div></body></html>"""

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/home")
def home():
    if "user_id" not in session:
        return redirect("/login")
    conn = get_db()
    cats = conn.execute("SELECT * FROM categories").fetchall()
    conn.close()
    cards = ""
    for cat in cats:
        cards += f"""
        <div class="cat-box">
            <h4>{cat['name']}</h4>
            <p>10 Questions &bull; MCQ</p>
            <a href="/quiz/{cat['id']}">Start Quiz</a>
        </div>"""
    return f"""<!DOCTYPE html><html><head><title>Home - Online Quiz System</title>{CSS}</head><body>
    {make_nav()}
    <div class="page-wrap">
        <div class="page-title">Welcome, {session['username']}! &nbsp; Choose a category below:</div>
        <div class="cat-row">{cards}</div>
    </div></body></html>"""

@app.route("/quiz/<int:cat_id>")
def quiz(cat_id):
    if "user_id" not in session:
        return redirect("/login")
    conn = get_db()
    cat  = conn.execute("SELECT name FROM categories WHERE id=?", (cat_id,)).fetchone()
    qs   = conn.execute("SELECT * FROM questions WHERE category_id=? ORDER BY RANDOM() LIMIT 10", (cat_id,)).fetchall()
    conn.close()
    if not qs or not cat:
        return redirect("/home")

    dots = "".join([f'<span>{i+1}</span>' for i in range(len(qs))])
    q_ids_hidden = "".join([f'<input type="hidden" name="q_ids" value="{q["id"]}">' for q in qs])

    all_questions_html = ""
    for i, q in enumerate(qs):
        display = "block" if i == 0 else "none"
        all_questions_html += f"""
        <div id="qblock_{i}" style="display:{display}">
          <div class="q-card">
            <h4>Q{i+1}. {q['question']}</h4>
            <label class="opt"><input type="radio" name="ans_{q['id']}" value="A"> &nbsp; A)&nbsp; {q['option_a']}</label>
            <label class="opt"><input type="radio" name="ans_{q['id']}" value="B"> &nbsp; B)&nbsp; {q['option_b']}</label>
            <label class="opt"><input type="radio" name="ans_{q['id']}" value="C"> &nbsp; C)&nbsp; {q['option_c']}</label>
            <label class="opt"><input type="radio" name="ans_{q['id']}" value="D"> &nbsp; D)&nbsp; {q['option_d']}</label>
          </div>
        </div>"""

    total = len(qs)
    return f"""<!DOCTYPE html><html><head><title>Quiz - {cat['name']}</title>{CSS}
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    </head><body>
    {make_nav()}
    <div class="page-wrap" style="max-width:720px;">
        <div class="quiz-top">
            <div class="quiz-info">
                <b>{cat['name']}</b> &nbsp;|&nbsp; <span id="qlabel">Question 1 of {total}</span>
            </div>
            <div class="timer" id="timer">10:00</div>
        </div>
        <div class="q-dots">{dots}</div>

        <form method="POST" action="/submit_quiz" id="myForm">
            <input type="hidden" name="cat_id" value="{cat_id}">
            {q_ids_hidden}
            {all_questions_html}
            <div class="btn-row">
                <button type="button" class="btn btn-blue" onclick="changeQ(-1)">&#8592; Previous</button>
                <button type="button" class="btn btn-blue" onclick="changeQ(1)">Next &#8594;</button>
                <button type="submit" class="btn btn-green" onclick="return confirm('Submit the quiz now?')">Submit Quiz</button>
            </div>
        </form>
    </div>

    <script>
        var cur = 0;
        var total = {total};

        function changeQ(dir) {{
            var next = cur + dir;
            if (next < 0 || next >= total) return;
            document.getElementById('qblock_' + cur).style.display = 'none';
            document.getElementById('qblock_' + next).style.display = 'block';
            cur = next;
            document.getElementById('qlabel').textContent = 'Question ' + (cur+1) + ' of ' + total;
        }}

        var secs = 600;
        var tEl = document.getElementById('timer');
        var t = setInterval(function() {{
            secs--;
            var m = Math.floor(secs/60);
            var s = secs % 60;
            tEl.textContent = (m<10?'0':'')+m+':'+(s<10?'0':'')+s;
            if (secs <= 60) tEl.style.color = '#c0392b';
            if (secs <= 0) {{
                clearInterval(t);
                alert('Time is up! Submitting your quiz.');
                document.getElementById('myForm').submit();
            }}
        }}, 1000);
    </script>
    </body></html>"""

@app.route("/submit_quiz", methods=["POST"])
def submit_quiz():
    if "user_id" not in session:
        return redirect("/login")

    cat_id = int(request.form.get("cat_id", 0))
    q_ids  = request.form.getlist("q_ids")

    conn = get_db()
    score = 0; wrong = 0; skipped = 0
    review = []

    for qid in q_ids:
        user_ans = request.form.get("ans_" + qid, "").strip()
        q = conn.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
        if not q:
            continue
        opts = {"A": q["option_a"], "B": q["option_b"], "C": q["option_c"], "D": q["option_d"]}
        if user_ans == "":
            status = "skip"; skipped += 1
        elif user_ans == q["correct_answer"]:
            status = "correct"; score += 1
        else:
            status = "wrong"; wrong += 1
        review.append({
            "q": q["question"], "user": user_ans,
            "correct": q["correct_answer"], "opts": opts, "status": status
        })

    total = len(q_ids)
    conn.execute(
        "INSERT INTO results (user_id,category_id,score,total,wrong,skipped) VALUES (?,?,?,?,?,?)",
        (session["user_id"], cat_id, score, total, wrong, skipped)
    )
    conn.commit()
    conn.close()

    pct = round(score / total * 100) if total > 0 else 0
    if pct >= 80:
        grade = "Excellent!"; g_color = "#27ae60"; g_bg = "#d4edda"
    elif pct >= 60:
        grade = "Good Job!"; g_color = "#2980b9"; g_bg = "#d6eaf8"
    elif pct >= 40:
        grade = "Average"; g_color = "#f39c12"; g_bg = "#fef9e7"
    else:
        grade = "Need Practice"; g_color = "#e74c3c"; g_bg = "#fdecea"

    review_items = ""
    for i, r in enumerate(review):
        q_text = r["q"]
        ua = r["user"]
        ca = r["correct"]
        opts = r["opts"]
        if r["status"] == "correct":
            ans_line = f'<span class="r-correct">&#10003; Your answer: {ua}) {opts.get(ua,"")} &mdash; Correct!</span>'
        elif r["status"] == "wrong":
            ans_line = f'<span class="r-wrong">&#10007; Your answer: {ua}) {opts.get(ua,"")} &nbsp;|&nbsp; Correct: {ca}) {opts.get(ca,"")}</span>'
        else:
            ans_line = f'<span class="r-skip">&#8212; Skipped &nbsp;|&nbsp; Correct answer: {ca}) {opts.get(ca,"")}</span>'
        review_items += f'<div class="r-item"><div class="r-q">Q{i+1}. {q_text}</div>{ans_line}</div>'

    return f"""<!DOCTYPE html><html><head><title>Result - Online Quiz System</title>{CSS}
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    </head><body>
    {make_nav()}
    <div class="page-wrap" style="max-width:700px;">
        <div class="result-card">
            <h2>Quiz Result</h2>
            <div class="big-num">{score} / {total}</div>
            <div class="three-stats">
                <div class="s-box"><div class="val" style="color:#27ae60">{score}</div><div class="lbl">Correct</div></div>
                <div class="s-box"><div class="val" style="color:#e74c3c">{wrong}</div><div class="lbl">Wrong</div></div>
                <div class="s-box"><div class="val" style="color:#f39c12">{skipped}</div><div class="lbl">Skipped</div></div>
            </div>
            <span class="grade-tag" style="background:{g_bg};color:{g_color}">{grade} ({pct}%)</span>
            <br><br>
            <a href="/home" class="link-btn lb-blue">Back to Home</a>
            &nbsp;
            <a href="/history" class="link-btn lb-green">View History</a>
        </div>

        <div class="chart-card">
            <h4>Performance Chart</h4>
            <canvas id="myChart" height="100"></canvas>
        </div>

        <div class="review-box">
            <h4>Answer Review</h4>
            {review_items}
        </div>
    </div>

    <script>
        var ctx = document.getElementById('myChart').getContext('2d');
        new Chart(ctx, {{
            type: 'bar',
            data: {{
                labels: ['Correct', 'Wrong', 'Skipped'],
                datasets: [{{
                    data: [{score}, {wrong}, {skipped}],
                    backgroundColor: ['#27ae60','#e74c3c','#f39c12'],
                    borderRadius: 4
                }}]
            }},
            options: {{
                plugins: {{ legend: {{ display: false }} }},
                scales: {{ y: {{ beginAtZero: true, ticks: {{ stepSize: 1 }} }} }}
            }}
        }});
    </script>
    </body></html>"""

@app.route("/history")
def history():
    if "user_id" not in session:
        return redirect("/login")
    conn = get_db()
    rows = conn.execute("""
        SELECT r.*, c.name as cat_name FROM results r
        JOIN categories c ON r.category_id=c.id
        WHERE r.user_id=? ORDER BY r.id DESC
    """, (session["user_id"],)).fetchall()
    conn.close()

    if not rows:
        tbody = '<tr><td colspan="8" style="text-align:center;padding:22px;color:#999;">You have not taken any quiz yet. Go to Home and start!</td></tr>'
    else:
        tbody = ""
        for i, r in enumerate(rows):
            pct = round(r["score"] / r["total"] * 100) if r["total"] else 0
            tbody += f"""<tr>
                <td>{i+1}</td><td>{r['cat_name']}</td>
                <td>{r['score']}/{r['total']}</td>
                <td style="color:#27ae60;font-weight:bold">{r['score']}</td>
                <td style="color:#e74c3c;font-weight:bold">{r['wrong']}</td>
                <td style="color:#f39c12;font-weight:bold">{r['skipped']}</td>
                <td><b>{pct}%</b></td>
                <td>{r['date'][:10]}</td>
            </tr>"""

    return f"""<!DOCTYPE html><html><head><title>My Results</title>{CSS}</head><body>
    {make_nav()}
    <div class="page-wrap">
        <div class="page-title">My Quiz History</div>
        <table>
            <thead>
            <tr><th>#</th><th>Category</th><th>Score</th><th>Correct</th><th>Wrong</th><th>Skipped</th><th>Percentage</th><th>Date</th></tr></thead>
            <tbody>{tbody}</tbody>
        </table>
    </div></body></html>"""

@app.route("/admin")
def admin():
    if not session.get("is_admin"):
        return redirect("/home")
    conn = get_db()
    users    = conn.execute("SELECT id,username,email,is_admin FROM users").fetchall()
    qs       = conn.execute("SELECT q.*,c.name as cat_name FROM questions q JOIN categories c ON q.category_id=c.id ORDER BY q.id DESC").fetchall()
    results  = conn.execute("SELECT r.*,u.username,c.name as cat_name FROM results r JOIN users u ON r.user_id=u.id JOIN categories c ON r.category_id=c.id ORDER BY r.id DESC").fetchall()
    cats     = conn.execute("SELECT * FROM categories").fetchall()
    conn.close()

    cat_opts = "".join([f'<option value="{c["id"]}">{c["name"]}</option>' for c in cats])

    user_rows = ""
    for u in users:
        role = "Admin" if u["is_admin"] else "Student"
        msg = "Delete user " + u["username"] + "?"
        del_btn = "" if u["is_admin"] else '<a href="/admin/del_user/' + str(u["id"]) + '" class="del" onclick="return confirm('' + msg + '')">Delete</a>'
        user_rows += f"<tr><td>{u['id']}</td><td>{u['username']}</td><td>{u['email']}</td><td>{role}</td><td>{del_btn}</td></tr>"

    q_rows = ""
    for q in qs:
        sq = q["question"][:55] + "..." if len(q["question"]) > 55 else q["question"]
        q_rows += f'<tr><td>{q["id"]}</td><td>{q["cat_name"]}</td><td>{sq}</td><td><b>{q["correct_answer"]}</b></td><td><a href="/admin/del_q/{q["id"]}" class="del" onclick="return confirm(\'Delete this question?\')">Delete</a></td></tr>'

    r_rows = ""
    for i, r in enumerate(results):
        pct = round(r["score"]/r["total"]*100) if r["total"] else 0
        r_rows += f'<tr><td>{i+1}</td><td>{r["username"]}</td><td>{r["cat_name"]}</td><td>{r["score"]}/{r["total"]}</td><td>{pct}%</td><td>{r["date"][:10]}</td></tr>'

    return f"""<!DOCTYPE html><html><head><title>Admin Panel</title>{CSS}</head><body>
    {make_nav()}
    <div class="page-wrap">
        <div class="page-title">Admin Panel</div>

        <div class="admin-form">
            <h4>Add New Question</h4>
            <form method="POST" action="/admin/add_q">
                <label>Category</label>
                <select name="cat_id">{cat_opts}</select>
                <label>Question</label>
                <input type="text" name="question" placeholder="Type the question here" required>
                <div class="two-col">
                    <div><label>Option A</label><input type="text" name="opt_a" placeholder="Option A" required></div>
                    <div><label>Option B</label><input type="text" name="opt_b" placeholder="Option B" required></div>
                </div>
                <div class="two-col">
                    <div><label>Option C</label><input type="text" name="opt_c" placeholder="Option C" required></div>
                    <div><label>Option D</label><input type="text" name="opt_d" placeholder="Option D" required></div>
                </div>
                <label>Correct Answer</label>
                <select name="correct" style="width:120px;margin-bottom:14px;">
                    <option value="A">A</option><option value="B">B</option>
                    <option value="C">C</option><option value="D">D</option>
                </select><br>
                <button type="submit" class="add-btn">Add Question</button>
            </form>
        </div>

        <div class="sec-title">All Users ({len(users)})</div>
        <table>
            <thead><tr><th>ID</th><th>Username</th><th>Email</th><th>Role</th><th>Action</th></tr></thead>
            <tbody>{user_rows}</tbody>
        </table>

        <div class="sec-title">All Questions ({len(qs)})</div>
        <table>
            <thead><tr><th>ID</th><th>Category</th><th>Question</th><th>Answer</th><th>Action</th></tr></thead>
            <tbody>{q_rows}</tbody>
        </table>

        <div class="sec-title">All Quiz Results ({len(results)})</div>
        <table>
            <thead><tr><th>#</th><th>User</th><th>Category</th><th>Score</th><th>%</th><th>Date</th></tr></thead>
            <tbody>{r_rows}</tbody>
        </table>
    </div></body></html>"""

@app.route("/admin/add_q", methods=["POST"])
def admin_add_q():
    if not session.get("is_admin"):
        return redirect("/home")
    conn = get_db()
    conn.execute(
        "INSERT INTO questions (category_id,question,option_a,option_b,option_c,option_d,correct_answer) VALUES (?,?,?,?,?,?,?)",
        (request.form["cat_id"], request.form["question"],
         request.form["opt_a"], request.form["opt_b"],
         request.form["opt_c"], request.form["opt_d"],
         request.form["correct"])
    )
    conn.commit()
    conn.close()
    return redirect("/admin")

@app.route("/admin/del_q/<int:qid>")
def admin_del_q(qid):
    if not session.get("is_admin"):
        return redirect("/home")
    conn = get_db()
    conn.execute("DELETE FROM questions WHERE id=?", (qid,))
    conn.commit()
    conn.close()
    return redirect("/admin")

@app.route("/admin/del_user/<int:uid>")
def admin_del_user(uid):
    if not session.get("is_admin"):
        return redirect("/home")
    if uid == session.get("user_id"):
        return redirect("/admin")
    conn = get_db()
    conn.execute("DELETE FROM users WHERE id=?", (uid,))
    conn.commit()
    conn.close()
    return redirect("/admin")

if __name__ == "__main__":
    setup()
    print("=" * 40)
    print("  Online Quiz System Started!")
    print("  URL  : http://127.0.0.1:5001")
    print("  Login: shivi / shivi123")
    print("=" * 40)
    app.run(debug=True, port=5001)
