from flask import Flask, render_template, redirect, url_for, request, jsonify,flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Patient
from config import Config
from seed_data import seed_data
from collections import Counter
from sqlalchemy import extract

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

with app.app_context():
    db.create_all()
    seed_data(app)

# ---------------- AUTH ----------------

@app.route('/')
def home():
    return redirect(url_for("login"))

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == "POST":
        username = request.form['username']
        password = generate_password_hash(request.form['password'])
        role = request.form['role']

        user = User(username=username, password=password, role=role)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))

    return render_template("register.html")

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect(url_for("dashboard"))
    return render_template("login.html")

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

# ---------------- DASHBOARD ----------------

@app.route('/dashboard')
@login_required
def dashboard():
    total_patients = Patient.query.count()
    diseases = Counter([p.disease for p in Patient.query.all()])
    return render_template("dashboard.html",
                           total=total_patients,
                           diseases=diseases)

# ---------------- REPORTS ----------------

from datetime import date

@app.route('/reports')
@login_required
def reports():

    total_patients = Patient.query.count()

    # If you don't have date field, remove this line
    today_patients = 0  

    male_count = Patient.query.filter_by(gender="Male").count()
    female_count = Patient.query.filter_by(gender="Female").count()

    # Top diseases
    diseases = Counter([p.disease for p in Patient.query.all()])
    top_diseases = diseases.most_common(5)  

    return render_template(
        "reports.html",
        total_patients=total_patients,
        today_patients=today_patients,
        male_count=male_count,
        female_count=female_count,
        top_diseases=top_diseases
     )

# ---------------- PATIENT MANAGEMENT ----------------

@app.route('/patients')
@login_required
def patients():
    patients = Patient.query.all()
    return render_template("patients.html", patients=patients)

@app.route('/add_patient', methods=['GET','POST'])
@login_required
def add_patient():
    if request.method == "POST":
        new_patient = Patient(
            name=request.form['name'],
            age=request.form['age'],
            gender=request.form['gender'],
            disease=request.form['disease']
        )
        db.session.add(new_patient)
        db.session.commit()
        return redirect(url_for('patients'))
    return render_template("add_patient.html")

@app.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    patient = Patient.query.get_or_404(id)
    db.session.delete(patient)
    db.session.commit()
    flash("Patient deleted successfully!", "success")
    return redirect(url_for('patients'))

# ---------------- EDIT PATIENT ----------------

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_patient(id):

    patient = Patient.query.get(id)

    if request.method == "POST":
        patient.name = request.form['name']
        patient.age = request.form['age']
        patient.gender = request.form['gender']
        patient.disease = request.form['disease']

        db.session.commit()
        return redirect(url_for('patients'))

    return render_template("edit_patient.html", patient=patient)

# ---------------- API FOR CHARTS ----------------

@app.route('/api/disease-data')
@login_required
def disease_data():
    data = Counter([p.disease for p in Patient.query.all()])
    return jsonify(data)

@app.route('/api/monthly-admissions')
@login_required
def monthly_data():
    results = db.session.query(
        extract('month', Patient.admission_date),
        db.func.count(Patient.id)
    ).group_by(extract('month', Patient.admission_date)).all()

    data = {int(month): count for month, count in results}
    return jsonify(data)

@app.route('/api/hospital-load')
@login_required
def hospital_load():

    total_patients = Patient.query.count()

    hospital_capacity = 3000   # maximum hospital capacity

    load_percentage = round((total_patients / hospital_capacity) * 100, 2)

    return jsonify({
        "patients": total_patients,
        "capacity": hospital_capacity,
        "percentage": load_percentage
    })

@app.route('/api/disease-network')
@login_required
def disease_network():

    from collections import Counter

    diseases = [p.disease for p in Patient.query.all()]
    counts = Counter(diseases)

    nodes = []
    edges = []

    disease_list = list(counts.keys())

    for i, disease in enumerate(disease_list):

        nodes.append({
            "id": i,
            "label": disease,   # THIS SHOWS NAME
            "value": counts[disease]
        })

        if i > 0:
            edges.append({
                "from": i-1,
                "to": i
            })

    return jsonify({
        "nodes": nodes,
        "edges": edges
    })

@app.route('/api/recovery-trend')
@login_required
def recovery_trend():

    from collections import defaultdict

    data = defaultdict(int)

    patients = Patient.query.all()

    for p in patients:

        if hasattr(p, "admission_date") and p.admission_date:
            month = p.admission_date.strftime("%Y-%m")
            data[month] += 1

    months = sorted(data.keys())
    counts = [data[m] for m in months]

    return jsonify({
        "months": months,
        "counts": counts
    })

@app.route('/api/disease-radar')
@login_required
def disease_radar():

    from collections import Counter

    diseases = [p.disease for p in Patient.query.all()]
    counts = Counter(diseases)

    top = counts.most_common(6)

    labels = [d[0] for d in top]
    values = [d[1] for d in top]

    return jsonify({
        "labels": labels,
        "values": values
    })

@app.route('/api/revenue-expense')
@login_required
def revenue_expense():

    import random

    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

    revenue = []
    expense = []
    profit = []

    for m in months:

        r = random.randint(20000,50000)
        e = random.randint(10000,30000)

        revenue.append(r)
        expense.append(e)
        profit.append(r - e)

    return jsonify({
        "months": months,
        "revenue": revenue,
        "expense": expense,
        "profit": profit
    })

if __name__ == "__main__":
    app.run(debug=True)
