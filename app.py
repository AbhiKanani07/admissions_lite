from flask import Flask, render_template_string, request, redirect, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = "infsci1500"

try:
    from config import DB_PASSWORD
except ImportError:
    DB_PASSWORD = ""

DB = {"host": "localhost", "user": "root", "password": DB_PASSWORD, "database": "scl_app"}

TEST_RANGES = {"SAT": (400, 1600), "GRE": (260, 340), "GMAT": (200, 800), "TOEFL": (0, 120)}


# helper functions for DB
def query(sql, params=()):
    """Run a SELECT and return the rows as a list of dictionaries."""
    conn = mysql.connector.connect(**DB)
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        conn.close()


def execute(sql, params=()):
    """Run an INSERT, UPDATE, or DELETE and save it."""
    conn = mysql.connector.connect(**DB)
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
    finally:
        conn.close()  # closes even if instance fails


def next_id(table, column):
    """Our IDs aren't AUTO_INCREMENT, so pick the highest ID + 1."""
    return query(f"SELECT COALESCE(MAX({column}), 0) + 1 AS n FROM {table}")[0]["n"]


# page layout in html, can change if needed

LAYOUT = """
<!doctype html>
<html><head><title>Pitt Admissions</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 1000px; margin: 0 auto; padding: 0 20px 40px; color: #1b2333; }
  nav { background: #003594; padding: 14px 20px; margin: 0 -20px 24px; }
  nav a { color: white; margin-right: 18px; text-decoration: none; font-weight: 600; }
  table { border-collapse: collapse; width: 100%; margin: 12px 0 24px; }
  th, td { border-bottom: 1px solid #d8deea; padding: 8px; text-align: left; }
  th { background: #f3f5fa; }
  input, select, button { padding: 6px 8px; margin: 4px 0; font-size: 15px; }
  button { background: #003594; color: white; border: 0; border-radius: 4px; cursor: pointer; }
  .error { background: #f8e4e2; color: #a3261e; padding: 10px; border-radius: 4px; }
  .success { background: #e2f1e8; color: #1b6e45; padding: 10px; border-radius: 4px; }
  form.box { background: #f3f5fa; padding: 14px; border-radius: 6px; margin-bottom: 20px; }
</style></head>
<body>
<nav>
  <a href="/">Applications</a>
  <a href="/applicant/new">Add applicant</a>
  <a href="/application/new">Start application</a>
  <a href="/stats">Statistics</a>
</nav>
{% for category, message in get_flashed_messages(with_categories=true) %}
  <p class="{{ category }}">{{ message }}</p>
{% endfor %}
{{ body|safe }}
</body></html>
"""


def page(body_template, **data):
    """Render a page's HTML inside the shared layout."""
    body = render_template_string(body_template, **data)
    return render_template_string(LAYOUT, body=body)


# ---------- page 1: search and browse applications ----------

@app.route("/")
def applications():
    name = request.args.get("name", "")
    status = request.args.get("status", "")
    year = request.args.get("year", "")

    sql = """
        SELECT i.app_ID, a.First_name, a.Last_name, d.Degree_name, d.Study_Level,
               i.Year_apply, i.App_status
        FROM IncomingApps i
        JOIN Applicants a ON a.Applicant_ID = i.Applicant_ID
        JOIN AppDegree d ON d.Degree_ID = i.Degree_ID
        WHERE (a.First_name LIKE %s OR a.Last_name LIKE %s)
    """
    params = [f"%{name}%", f"%{name}%"]
    if status:
        sql += " AND i.App_status = %s"
        params.append(status)
    if year:
        sql += " AND i.Year_apply = %s"
        params.append(year)
    sql += " ORDER BY i.Year_apply DESC, i.app_ID"

    rows = query(sql, params)
    return page("""
        <h1>Applications</h1>
        <form class="box" method="get">
          Name <input name="name" value="{{ name }}">
          Status <select name="status">
            <option value="">Any</option>
            {% for s in ['Pending', 'Accepted', 'Rejected'] %}
              <option {{ 'selected' if s == status }}>{{ s }}</option>
            {% endfor %}
          </select>
          Year <input name="year" value="{{ year }}" size="5">
          <button>Search</button>
        </form>
        <table>
          <tr><th>App</th><th>Applicant</th><th>Program</th><th>Year</th><th>Status</th></tr>
          {% for r in rows %}
          <tr>
            <td><a href="/application/{{ r.app_ID }}">{{ r.app_ID }}</a></td>
            <td>{{ r.First_name }} {{ r.Last_name }}</td>
            <td>{{ r.Degree_name }} ({{ r.Study_Level }})</td>
            <td>{{ r.Year_apply }}</td>
            <td>{{ r.App_status }}</td>
          </tr>
          {% else %}
          <tr><td colspan="5">No applications match.</td></tr>
          {% endfor %}
        </table>
    """, rows=rows, name=name, status=status, year=year)


# applicant page

@app.route("/applicant/new", methods=["GET", "POST"])
def new_applicant():
    if request.method == "POST":
        f = request.form
        # Error checking before touching the database
        if not all([f["first"], f["last"], f["email"], f["town"], f["state"], f["zip"], f["address"]]):
            flash("Fill in every field except high school.", "error")
        elif "@" not in f["email"]:
            flash("Enter a valid email address.", "error")
        elif len(f["zip"]) != 5 or not f["zip"].isdigit():
            flash("ZIP code must be 5 digits.", "error")
        else:
            try:
                new_id = next_id("Applicants", "Applicant_ID")
                execute("""INSERT INTO Applicants
                           (Applicant_ID, First_name, Last_name, Email, HS, Town, State, Zip, Address)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                        (new_id, f["first"], f["last"], f["email"], f["hs"] or None,
                         f["town"], f["state"].upper(), f["zip"], f["address"]))
                flash(f"Added applicant {new_id}.", "success")
                return redirect("/application/new")
            except mysql.connector.IntegrityError:
                # The UNIQUE constraint on Email blocks duplicates
                flash("That email is already used by another applicant.", "error")

    return page("""
        <h1>Add applicant</h1>
        <form class="box" method="post">
          First name <input name="first"> Last name <input name="last"><br>
          Email <input name="email"> High school (optional) <input name="hs"><br>
          Address <input name="address"> Town <input name="town"><br>
          State <input name="state" size="3" maxlength="2"> ZIP <input name="zip" size="6" maxlength="5"><br>
          <button>Add applicant</button>
        </form>
    """)


# start an application

@app.route("/application/new", methods=["GET", "POST"])
def new_application():
    if request.method == "POST":
        f = request.form
        year = int(f["year"]) if f["year"].isdigit() else 0
        if not (2000 <= year <= 2100):
            flash("Year must be between 2000 and 2100.", "error")
        else:
            try:
                new_id = next_id("IncomingApps", "app_ID")
                execute("""INSERT INTO IncomingApps (app_ID, Applicant_ID, Year_apply, Degree_ID)
                           VALUES (%s, %s, %s, %s)""",
                        (new_id, f["applicant"], year, f["degree"]))
                flash(f"Created application {new_id}.", "success")
                return redirect(f"/application/{new_id}")
            except mysql.connector.IntegrityError:
                # UNIQUE (Applicant_ID, Degree_ID, Year_apply) blocks duplicates
                flash("This applicant already applied to that program that year.", "error")

    applicants = query("SELECT Applicant_ID, First_name, Last_name FROM Applicants ORDER BY Last_name")
    degrees = query("SELECT Degree_ID, Degree_name FROM AppDegree ORDER BY Degree_name")
    return page("""
        <h1>Start application</h1>
        <form class="box" method="post">
          Applicant <select name="applicant">
            {% for a in applicants %}<option value="{{ a.Applicant_ID }}">{{ a.Last_name }}, {{ a.First_name }}</option>{% endfor %}
          </select><br>
          Program <select name="degree">
            {% for d in degrees %}<option value="{{ d.Degree_ID }}">{{ d.Degree_name }}</option>{% endfor %}
          </select><br>
          Year <input name="year" value="2026" size="5"><br>
          <button>Create application</button>
        </form>
    """, applicants=applicants, degrees=degrees)


# one person's application

@app.route("/application/<int:app_id>", methods=["GET", "POST"])
def application_detail(app_id):
    if request.method == "POST":
        action = request.form["action"]

        if action == "decision":
            status = request.form["status"]
            paid = query("""SELECT COUNT(*) AS n FROM Payment
                            WHERE App_id = %s AND Payment_status = 'Successful'""", (app_id,))[0]["n"]
            # Business rule: no decision until the fee is paid
            if status != "Pending" and paid == 0:
                flash("Can't decide until the application fee is paid.", "error")
            else:
                execute("UPDATE IncomingApps SET App_status = %s, Admin_ID = %s WHERE app_ID = %s",
                        (status, request.form["admin"] or None, app_id))
                flash(f"Application marked {status}.", "success")

        elif action == "score":
            test = request.form["test"]
            score = request.form["score"]
            low, high = TEST_RANGES[test]
            if not score.isdigit() or not (low <= int(score) <= high):
                flash(f"{test} scores must be between {low} and {high}.", "error")
            else:
                try:
                    execute("""INSERT INTO TestScores (Test_Score_ID, Test_Name, Score, application_ID)
                               VALUES (%s, %s, %s, %s)""",
                            (next_id("TestScores", "Test_Score_ID"), test, int(score), app_id))
                    flash(f"Added {test} score.", "success")
                except mysql.connector.IntegrityError:
                    # UNIQUE (application_ID, Test_Name) blocks a second score for the same test
                    flash(f"This application already has a score for {test}.", "error")

        elif action == "payment":
            execute("""INSERT INTO Payment (Payment_id, Payment_type, Amount, App_id, Payment_status)
                       VALUES (%s, %s, %s, %s, 'Successful')""",
                    (next_id("Payment", "Payment_id"), request.form["type"],
                     request.form["amount"], app_id))
            flash("Payment recorded.", "success")

        return redirect(f"/application/{app_id}")

    found = query("""
        SELECT i.*, a.First_name, a.Last_name, d.Degree_name, d.Study_Level
        FROM IncomingApps i
        JOIN Applicants a ON a.Applicant_ID = i.Applicant_ID
        JOIN AppDegree d ON d.Degree_ID = i.Degree_ID
        WHERE i.app_ID = %s""", (app_id,))
    if not found:
        return page("<h1>Application not found</h1>"), 404
    scores = query("SELECT Test_Name, Score FROM TestScores WHERE application_ID = %s", (app_id,))
    payments = query("SELECT Payment_type, Amount, Payment_status FROM Payment WHERE App_id = %s", (app_id,))
    admins = query("SELECT Admin_ID, First_name, Last_name FROM Admin")

    return page("""
        <h1>Application {{ a.app_ID }}: {{ a.First_name }} {{ a.Last_name }}</h1>
        <p>{{ a.Degree_name }} ({{ a.Study_Level }}), {{ a.Year_apply }}. Status: <b>{{ a.App_status }}</b></p>

        <h2>Decision</h2>
        <form class="box" method="post">
          <input type="hidden" name="action" value="decision">
          Reviewer <select name="admin">
            <option value="">Unassigned</option>
            {% for ad in admins %}<option value="{{ ad.Admin_ID }}" {{ 'selected' if ad.Admin_ID == a.Admin_ID }}>{{ ad.First_name }} {{ ad.Last_name }}</option>{% endfor %}
          </select>
          Status <select name="status">
            {% for s in ['Pending', 'Accepted', 'Rejected'] %}<option {{ 'selected' if s == a.App_status }}>{{ s }}</option>{% endfor %}
          </select>
          <button>Save</button>
        </form>

        <h2>Test scores</h2>
        <table>
          <tr><th>Test</th><th>Score</th></tr>
          {% for s in scores %}<tr><td>{{ s.Test_Name }}</td><td>{{ s.Score }}</td></tr>
          {% else %}<tr><td colspan="2">No scores yet.</td></tr>{% endfor %}
        </table>
        <form class="box" method="post">
          <input type="hidden" name="action" value="score">
          Test <select name="test">{% for t in tests %}<option>{{ t }}</option>{% endfor %}</select>
          Score <input name="score" size="6">
          <button>Add score</button>
        </form>

        <h2>Payments</h2>
        <table>
          <tr><th>Method</th><th>Amount</th><th>Status</th></tr>
          {% for p in payments %}<tr><td>{{ p.Payment_type }}</td><td>${{ p.Amount }}</td><td>{{ p.Payment_status }}</td></tr>
          {% else %}<tr><td colspan="3">No payments yet.</td></tr>{% endfor %}
        </table>
        <form class="box" method="post">
          <input type="hidden" name="action" value="payment">
          Method <select name="type"><option>Credit Card</option><option>Debit Card</option><option>PayPal</option></select>
          Amount <input name="amount" value="{{ '50.00' if a.Study_Level == 'Graduate' else '45.00' }}" size="7">
          <button>Record payment</button>
        </form>
    """, a=found[0], scores=scores, payments=payments, admins=admins, tests=TEST_RANGES.keys())


# statistics page

@app.route("/stats")
def stats():
    by_year = query("""
        SELECT Year_apply,
               COUNT(*) AS total,
               SUM(CASE WHEN App_status = 'Accepted' THEN 1 ELSE 0 END) AS accepted,
               ROUND(100 * SUM(CASE WHEN App_status = 'Accepted' THEN 1 ELSE 0 END)
                     / NULLIF(SUM(CASE WHEN App_status <> 'Pending' THEN 1 ELSE 0 END), 0), 1) AS rate
        FROM IncomingApps
        GROUP BY Year_apply
        ORDER BY Year_apply DESC""")
    avg_scores = query("""
        SELECT d.Study_Level, t.Test_Name, COUNT(*) AS n, ROUND(AVG(t.Score), 1) AS avg_score
        FROM TestScores t
        JOIN IncomingApps i ON i.app_ID = t.application_ID
        JOIN AppDegree d ON d.Degree_ID = i.Degree_ID
        GROUP BY d.Study_Level, t.Test_Name
        ORDER BY d.Study_Level, t.Test_Name""")
    by_program = query("""
        SELECT d.Degree_name, COUNT(i.app_ID) AS apps
        FROM AppDegree d
        LEFT JOIN IncomingApps i ON i.Degree_ID = d.Degree_ID
        GROUP BY d.Degree_ID, d.Degree_name
        ORDER BY apps DESC""")
    multi = query("""
        SELECT a.First_name, a.Last_name, COUNT(*) AS apps
        FROM IncomingApps i
        JOIN Applicants a ON a.Applicant_ID = i.Applicant_ID
        GROUP BY a.Applicant_ID, a.First_name, a.Last_name
        HAVING COUNT(*) > 1""")

    return page("""
        <h1>Statistics</h1>
        <h2>Applications per year</h2>
        <table><tr><th>Year</th><th>Applications</th><th>Accepted</th><th>Acceptance rate</th></tr>
        {% for r in by_year %}<tr><td>{{ r.Year_apply }}</td><td>{{ r.total }}</td><td>{{ r.accepted }}</td>
          <td>{{ r.rate ~ '%' if r.rate is not none else 'No decisions yet' }}</td></tr>{% endfor %}</table>

        <h2>Average test scores (undergraduate vs. graduate)</h2>
        <table><tr><th>Level</th><th>Test</th><th>Count</th><th>Average</th></tr>
        {% for r in avg_scores %}<tr><td>{{ r.Study_Level }}</td><td>{{ r.Test_Name }}</td><td>{{ r.n }}</td><td>{{ r.avg_score }}</td></tr>{% endfor %}</table>

        <h2>Applications per program</h2>
        <table><tr><th>Program</th><th>Applications</th></tr>
        {% for r in by_program %}<tr><td>{{ r.Degree_name }}</td><td>{{ r.apps }}</td></tr>{% endfor %}</table>

        <h2>Applicants with more than one application</h2>
        <table><tr><th>Applicant</th><th>Applications</th></tr>
        {% for r in multi %}<tr><td>{{ r.First_name }} {{ r.Last_name }}</td><td>{{ r.apps }}</td></tr>{% endfor %}</table>
    """, by_year=by_year, avg_scores=avg_scores, by_program=by_program, multi=multi)


if __name__ == "__main__":
    app.run(debug=True)
