import os
import re
import signal
import sqlite3
import sys
from contextlib import closing

from flask import Flask, render_template, request, jsonify, redirect, url_for

app = Flask(__name__)

# Everything the portal saves lives inside this one directory (mount a volume here).
app.config['DATA_DIR'] = os.environ.get('DATA_DIR', 'data')


def get_db():
    data_dir = app.config['DATA_DIR']
    os.makedirs(data_dir, exist_ok=True)
    db = sqlite3.connect(os.path.join(data_dir, 'submissions.db'))
    db.row_factory = sqlite3.Row
    db.execute(
        'CREATE TABLE IF NOT EXISTS submissions ('
        'id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, '
        'reg_num TEXT NOT NULL, title TEXT NOT NULL, submission_url TEXT NOT NULL)'
    )
    return db


def load_submissions():
    with closing(get_db()) as db:
        return db.execute('SELECT * FROM submissions ORDER BY id').fetchall()


def save_submission(submission):
    with closing(get_db()) as db, db:
        db.execute(
            'INSERT INTO submissions (name, reg_num, title, submission_url) '
            'VALUES (:name, :reg_num, :title, :submission_url)', submission)


# Basic URL validation pattern
URL_REGEX = re.compile(
    r'^(https?://)'     # http:// or https://
    r'([a-zA-Z0-9.-]+)' # domain/host
    r'(\:[0-9]+)?'      # optional port
    r'(/.*)?$'          # path
)

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html', submissions=load_submissions())

@app.route('/health', methods=['GET'])
def health():
    # Reads the database, so an unusable data directory reports as unhealthy.
    return jsonify({'status': 'ok', 'submissions': len(load_submissions())})

@app.route('/submit', methods=['POST'])
def submit():
    data = request.form if request.form else request.get_json(silent=True) or {}

    name = data.get('name', '').strip()
    reg_num = data.get('reg_num', '').strip()
    title = data.get('title', '').strip()
    submission_url = data.get('submission_url', '').strip()

    # Requirement 1: Validate required fields
    if not name or not reg_num or not title or not submission_url:
        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                'status': 'error',
                'message': 'All fields (Name, Registration Number, Title, Submission URL) are required.'
            }), 400
        return render_template('index.html', submissions=load_submissions(), error_message="All fields are required!"), 400

    # Requirement 1: Validate submission URL format
    if not URL_REGEX.match(submission_url):
        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                'status': 'error',
                'message': 'Invalid submission URL provided.'
            }), 400
        return render_template('index.html', submissions=load_submissions(), error_message="Invalid submission URL provided!"), 400

    submission = {
        'name': name,
        'reg_num': reg_num,
        'title': title,
        'submission_url': submission_url
    }

    save_submission(submission)

    if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'status': 'success', 'data': submission}), 201

    # Standard browser form submission redirect back to home page
    return redirect(url_for('index'))

if __name__ == '__main__':
    from waitress import serve

    # Python runs as PID 1 in the container, so handle "docker stop" explicitly.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    port = int(os.environ.get('PORT', '5000'))
    print(f"Portal on 0.0.0.0:{port}, data in {app.config['DATA_DIR']}", flush=True)
    serve(app, host='0.0.0.0', port=port)