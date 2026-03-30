from flask import Flask, render_template, request, jsonify, send_from_directory
import json
import os

# 1. Path Setup
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')
STATIC_DIR = os.path.join(BASE_DIR, 'static')

# 2. Flask Setup
app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)

# 3. Database File
DB_FILE = os.path.join(BASE_DIR, 'database.json')

# ---------------- DATABASE FUNCTIONS ---------------- #

def load_db():
    if not os.path.exists(DB_FILE):
        return {"students": {}, "teachers": {}, "assessments": []}
    with open(DB_FILE, 'r') as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=4)

# ---------------- ROUTES ---------------- #

@app.route('/')
def index():
    return render_template('index.html')

# -------- STUDENT -------- #

@app.route('/register_student', methods=['POST'])
def register_student():
    data = request.json
    db = load_db()

    roll_no = data['roll_number']

    if roll_no in db['students']:
        return jsonify({"status": "error", "message": "Roll Number Already Exists!"})

    db['students'][roll_no] = {
        "name": data['name'],
        "age": data['age'],
        "password": data['password'],
        "roll_number": roll_no
    }

    save_db(db)
    return jsonify({"status": "success", "message": "Student registered successfully!"})


@app.route('/login_student', methods=['POST'])
def login_student():
    data = request.json
    db = load_db()

    roll_no = data['roll_number']
    password = data['password']

    if roll_no in db['students'] and db['students'][roll_no]['password'] == password:
        return jsonify({"status": "success", "name": db['students'][roll_no]['name']})

    return jsonify({"status": "error", "message": "Invalid Roll Number or Password!"})


@app.route('/student_dashboard')
def student_dashboard():
    return render_template('student.html')


# -------- SUBMIT ASSESSMENT -------- #

@app.route('/submit_assessment', methods=['POST'])
def submit_assessment():
    data = request.json
    db = load_db()

    db['assessments'].append({
        "roll_number": data.get('roll_number'),
        "name": data.get('name'),
        "face_reaction": data.get('face_reaction'),
        "quiz_mood": data.get('quiz_mood'),
        "status": data.get('status'),
        "image_data": data.get('image_data'),
        "date": data.get('date')
    })

    save_db(db)

    return jsonify({"message": "Assessment saved successfully!"})


# -------- TEACHER -------- #

@app.route('/register_teacher', methods=['POST'])
def register_teacher():
    data = request.json
    db = load_db()

    username = data['username']

    if username in db['teachers']:
        return jsonify({"status": "error", "message": "Username already exists!"})

    db['teachers'][username] = {
        "password": data['password']
    }

    save_db(db)
    return jsonify({"status": "success"})


@app.route('/login_teacher', methods=['POST'])
def login_teacher():
    data = request.json
    db = load_db()

    username = data['username']
    password = data['password']

    if username in db['teachers'] and db['teachers'][username]['password'] == password:
        return jsonify({"status": "success"})

    return jsonify({"status": "error", "message": "Invalid Username or Password!"})


@app.route('/teacher_dashboard')
def teacher_dashboard():
    return render_template('teacher.html')


# -------- GET ALL DATA -------- #

@app.route('/get_all_assessments', methods=['GET'])
def get_all_assessments():
    db = load_db()
    return jsonify(db['assessments'])


# -------- STATIC FILE FIX -------- #

@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory(app.static_folder, filename)


# ---------------- RUN APP ---------------- #

if __name__ == '__main__':
    app.run(debug=True)
