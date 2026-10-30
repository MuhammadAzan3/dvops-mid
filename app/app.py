import re
from flask import Flask, render_template, request, jsonify, redirect, url_for

app = Flask(__name__)

# Temporary in-memory list to store valid submissions
submissions = []

# Basic URL validation pattern
URL_REGEX = re.compile(
    r'^(https?://)'     # http:// or https://
    r'([a-zA-Z0-9.-]+)' # domain/host
    r'(\:[0-9]+)?'      # optional port
    r'(/.*)?$'          # path
)

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html', submissions=submissions)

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
        return render_template('index.html', submissions=submissions, error_message="All fields are required!"), 400

    # Requirement 1: Validate submission URL format
    if not URL_REGEX.match(submission_url):
        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                'status': 'error',
                'message': 'Invalid submission URL provided.'
            }), 400
        return render_template('index.html', submissions=submissions, error_message="Invalid submission URL provided!"), 400

    submission = {
        'name': name,
        'reg_num': reg_num,
        'title': title,
        'submission_url': submission_url
    }

    submissions.append(submission)

    if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'status': 'success', 'data': submission}), 201

    # Standard browser form submission redirect back to home page
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)